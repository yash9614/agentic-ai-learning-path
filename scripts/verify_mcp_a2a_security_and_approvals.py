#!/usr/bin/env python3
"""Offline verification for the MCP / A2A security and production approvals guides:
1. MCP resource subscriptions are per URI; unsubscribe is safe; notifications carry only the URI
2. A2A API-key authentication: hashed key lookup, public card path, 401 for missing/invalid keys
3. A2A per-skill authorization: missing scope -> task REJECTED; scope enforced at the action
4. Text-prefix skill detection can misclassify booking requests
5. Deterministic refund eligibility rules and customer ownership check
6. LLM recommendation vs verified data -> MANUAL_REVIEW / AWAITING_APPROVAL
7. Approval: state check (409), re-validation at approval time, amount mismatch, double approval
8. Ticket failure handling: unfinished flow -> FAILED

100% standard library, no API keys, deterministic.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

RESULTS: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    RESULTS.append((name, ok))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}")


# ---------------------------------------------------------------- 1. subscriptions
class SubscriptionHub:
    def __init__(self, uris):
        self.subscribers = {u: set() for u in uris}
        self.sent: list[tuple[str, str, dict]] = []

    def subscribe(self, client, uri):
        if uri not in self.subscribers:
            return "error: unknown resource"
        self.subscribers[uri].add(client)
        return "ok"

    def unsubscribe(self, client, uri):
        if uri in self.subscribers:
            self.subscribers[uri].discard(client)  # safe if absent
        return "ok"

    def notify(self, uri):
        for client in sorted(self.subscribers.get(uri, ())):
            self.sent.append((client, "notifications/resources/updated", {"uri": uri}))


def test_subscriptions() -> None:
    hub = SubscriptionHub(["notes://all", "tasks://all"])
    hub.subscribe("client-a", "notes://all")
    hub.subscribe("client-a", "notes://all")  # duplicate subscription
    hub.notify("notes://all")
    once = len(hub.sent) == 1
    hub.sent.clear()
    hub.notify("tasks://all")  # client only subscribed to notes
    per_uri = hub.sent == []
    hub.unsubscribe("client-a", "notes://all")
    safe_double_unsub = hub.unsubscribe("client-a", "notes://all") == "ok"
    hub.notify("notes://all")
    after_unsub = hub.sent == []
    unknown = hub.subscribe("client-b", "missing://x").startswith("error")
    hub.subscribe("client-b", "tasks://all")
    hub.notify("tasks://all")
    hint_only = hub.sent == [("client-b", "notifications/resources/updated", {"uri": "tasks://all"})]
    check("1. MCP subscriptions: per-URI delivery, deduplicated, safe unsubscribe, URI-only hint",
          once and per_uri and safe_double_unsub and after_unsub and unknown and hint_only)


# ---------------------------------------------------------------- 2. authentication
CARD_PATH = "/.well-known/agent-card.json"
PUBLIC_PATHS = {CARD_PATH}


def sha(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


READER_KEY = "demo-reader-key-0123456789"
BOOKER_KEY = "demo-booker-key-0123456789"
KEY_STORE = {
    sha(READER_KEY): {"client": "travel-reader", "scopes": ["hotels:search"]},
    sha(BOOKER_KEY): {"client": "travel-booker", "scopes": ["hotels:search", "hotels:book"]},
}


def authenticate(path: str, headers: dict):
    """Returns ("public", None) | ("ok", entry) | (401, reason)."""
    if path in PUBLIC_PATHS:
        return "public", None
    key = headers.get("X-API-Key")
    if not key:
        return 401, "missing API key"
    entry = KEY_STORE.get(sha(key))
    if entry is None:
        return 401, "invalid API key"
    return "ok", entry


def test_authentication() -> None:
    stored_hashes_only = all(READER_KEY not in h and BOOKER_KEY not in h for h in KEY_STORE)
    card = authenticate(CARD_PATH, {}) == ("public", None)
    missing = authenticate("/", {}) == (401, "missing API key")
    invalid = authenticate("/", {"X-API-Key": "not-a-real-key"}) == (401, "invalid API key")
    status, reader = authenticate("/", {"X-API-Key": READER_KEY})
    reader_ok = status == "ok" and reader["client"] == "travel-reader" and reader["scopes"] == ["hotels:search"]
    status, booker = authenticate("/", {"X-API-Key": BOOKER_KEY})
    booker_ok = status == "ok" and "hotels:book" in booker["scopes"]
    check("2. A2A authentication: public card, 401 missing/invalid key, hashed lookup resolves client + scopes",
          stored_hashes_only and card and missing and invalid and reader_ok and booker_ok)


# ---------------------------------------------------------------- 3 & 4. authorization
def prefix_skill(message: str) -> str:
    return "book_hotel" if message.strip().lower().startswith("book") else "search_hotels"


SKILL_SCOPES = {"search_hotels": "hotels:search", "book_hotel": "hotels:book"}


def execute(message: str, scopes: list[str], skill_of=prefix_skill, enforce_at_action=False) -> str:
    skill = skill_of(message)
    needed = SKILL_SCOPES[skill]
    if needed not in scopes:
        return "REJECTED"
    if enforce_at_action and skill == "search_hotels" and "book" in message.lower() and "hotels:book" not in scopes:
        # defense in depth: the action itself requires the booking scope
        return "REJECTED"
    return "COMPLETED"


def explicit_skill(skill_id: str):
    return lambda _message: skill_id


def test_authorization() -> None:
    reader = KEY_STORE[sha(READER_KEY)]["scopes"]
    booker = KEY_STORE[sha(BOOKER_KEY)]["scopes"]
    reader_search = execute("Hotels in Tokyo?", reader) == "COMPLETED"
    reader_book = execute("Book Sakura Inn for 1 night", reader) == "REJECTED"
    booker_book = execute("Book Sakura Inn for 1 night", booker) == "COMPLETED"
    check("3. A2A authorization: reader can search, reader booking -> REJECTED, booker booking -> COMPLETED",
          reader_search and reader_book and booker_book)

    sneaky = "Can you book Sakura Inn?"
    misclassified = prefix_skill(sneaky) == "search_hotels"
    prefix_lets_reader_book = execute(sneaky, reader) == "COMPLETED"
    fixed_by_action = execute(sneaky, reader, enforce_at_action=True) == "REJECTED"
    fixed_by_explicit = execute(sneaky, reader, skill_of=explicit_skill("book_hotel")) == "REJECTED"
    check("4. Prefix skill detection misclassifies 'Can you book ...'; action-level or explicit skill check blocks it",
          misclassified and prefix_lets_reader_book and fixed_by_action and fixed_by_explicit)


# ---------------------------------------------------------------- 5. refund rules
NOW = datetime(2026, 12, 22, tzinfo=timezone.utc)
ORDERS = {
    1: {"customer_id": 1, "payment_status": "PAID", "refunded": False, "completed": False,
        "purchase_date": NOW - timedelta(days=2), "amount": 1500},
    2: {"customer_id": 2, "payment_status": "PAID", "refunded": True, "completed": False,
        "purchase_date": NOW - timedelta(days=1), "amount": 900},
    3: {"customer_id": 3, "payment_status": "PAID", "refunded": False, "completed": False,
        "purchase_date": NOW - timedelta(days=8), "amount": 700},
    4: {"customer_id": 1, "payment_status": "PENDING", "refunded": False, "completed": False,
        "purchase_date": NOW - timedelta(days=1), "amount": 500},
}


def evaluate_order(order, now=NOW):
    if order is None:
        return False, "Order not found", 0
    if order["payment_status"] != "PAID":
        return False, "Order is not paid", 0
    if order["refunded"]:
        return False, "Order already refunded", 0
    if order["completed"]:
        return False, "Course already completed", 0
    if now - order["purchase_date"] > timedelta(days=7):
        return False, "Refund period has expired", 0
    if not order["amount"] or order["amount"] <= 0:
        return False, "Invalid refund amount", 0
    return True, "Order is eligible for refund", order["amount"]


def check_refund_eligibility(customer_id, order_id, now=NOW):
    order = ORDERS.get(order_id)
    if order is None or order["customer_id"] != customer_id:
        order = None  # ownership check: other customers' orders look "not found"
    return evaluate_order(order, now)


def test_rules() -> None:
    ok = check_refund_eligibility(1, 1) == (True, "Order is eligible for refund", 1500)
    dup = check_refund_eligibility(2, 2)[1] == "Order already refunded"
    expired = check_refund_eligibility(3, 3)[1] == "Refund period has expired"
    unpaid = check_refund_eligibility(1, 4)[1] == "Order is not paid"
    foreign = check_refund_eligibility(2, 1)[1] == "Order not found"
    boundary = evaluate_order(dict(ORDERS[1], purchase_date=NOW - timedelta(days=7)))[0] is True
    check("5. Deterministic refund rules: eligible, duplicate, expired, unpaid, ownership, 7-day boundary",
          ok and dup and expired and unpaid and foreign and boundary)


# ---------------------------------------------------------------- 6. recommendation check
def refund_branch(customer_id, order_id, recommendation):
    if order_id is None:
        return "ORDER_REQUIRED"
    eligible, reason, amount = check_refund_eligibility(customer_id, order_id)
    if not eligible:
        return "REFUND_NOT_ELIGIBLE"
    if not recommendation["eligible"] or recommendation["refund_amount"] != amount:
        return "MANUAL_REVIEW"
    return "AWAITING_APPROVAL"


def test_recommendation() -> None:
    agree = refund_branch(1, 1, {"eligible": True, "refund_amount": 1500}) == "AWAITING_APPROVAL"
    wrong_amount = refund_branch(1, 1, {"eligible": True, "refund_amount": 1200}) == "MANUAL_REVIEW"
    disagrees = refund_branch(1, 1, {"eligible": False, "refund_amount": 0}) == "MANUAL_REVIEW"
    no_order = refund_branch(1, None, {"eligible": True, "refund_amount": 1500}) == "ORDER_REQUIRED"
    ineligible = refund_branch(3, 3, {"eligible": True, "refund_amount": 700}) == "REFUND_NOT_ELIGIBLE"
    check("6. LLM recommendation compared with verified data: agree -> AWAITING_APPROVAL, mismatch -> MANUAL_REVIEW",
          agree and wrong_amount and disagrees and no_order and ineligible)


# ---------------------------------------------------------------- 7. approval
def decide_refund(ticket, approved, now=NOW):
    if ticket["status"] != "AWAITING_APPROVAL":
        return 409, ticket["status"]
    if not approved:
        ticket["status"] = "REFUND_REJECTED"
        return 200, ticket["status"]
    order = ORDERS[ticket["order_id"]]
    eligible, _, amount = evaluate_order(order, now)
    if not eligible:
        ticket["status"] = "REFUND_NOT_ELIGIBLE"
        return 200, ticket["status"]
    if amount != ticket["refund_amount"]:
        ticket["status"] = "MANUAL_REVIEW"
        return 200, ticket["status"]
    order["refunded"] = True
    ticket["status"] = "REFUND_SIMULATED"
    return 200, ticket["status"]


def test_approval() -> None:
    ORDERS[1]["refunded"] = False
    t = {"order_id": 1, "status": "AWAITING_APPROVAL", "refund_amount": 1500}
    first = decide_refund(t, True) == (200, "REFUND_SIMULATED") and ORDERS[1]["refunded"]
    second = decide_refund(t, True)[0] == 409  # already decided -> conflict, no double refund
    ORDERS[1]["refunded"] = False

    t2 = {"order_id": 1, "status": "AWAITING_APPROVAL", "refund_amount": 1500}
    rejected = decide_refund(t2, False) == (200, "REFUND_REJECTED") and not ORDERS[1]["refunded"]

    t3 = {"order_id": 1, "status": "AWAITING_APPROVAL", "refund_amount": 1500}
    ORDERS[1]["completed"] = True  # condition changed between request and approval
    revalidated = decide_refund(t3, True) == (200, "REFUND_NOT_ELIGIBLE") and not ORDERS[1]["refunded"]
    ORDERS[1]["completed"] = False

    t4 = {"order_id": 1, "status": "AWAITING_APPROVAL", "refund_amount": 999}
    mismatch = decide_refund(t4, True) == (200, "MANUAL_REVIEW") and not ORDERS[1]["refunded"]

    t5 = {"order_id": 1, "status": "PROCESSING", "refund_amount": 1500}
    not_pending = decide_refund(t5, True)[0] == 409
    check("7. Approval: execute once, second approval -> 409, reject, re-validation, amount mismatch, wrong state",
          first and second and rejected and revalidated and mismatch and not_pending)


# ---------------------------------------------------------------- 8. failure handling
def persist_flow_result(flow_status, raised=False):
    if raised or flow_status in ("PENDING", "PROCESSING"):
        return 502, "FAILED"
    return 200, flow_status


def test_failure() -> None:
    a = persist_flow_result("PROCESSING") == (502, "FAILED")
    b = persist_flow_result("AWAITING_APPROVAL", raised=True) == (502, "FAILED")
    c = persist_flow_result("AWAITING_APPROVAL") == (200, "AWAITING_APPROVAL")
    check("8. Unfinished or failed flow ends as FAILED with HTTP 502; completed flow keeps its status", a and b and c)


def main() -> int:
    for t in (test_subscriptions, test_authentication, test_authorization, test_rules,
              test_recommendation, test_approval, test_failure):
        t()
    passed = sum(ok for _, ok in RESULTS)
    print(f"\n{passed}/{len(RESULTS)} checks passed")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
