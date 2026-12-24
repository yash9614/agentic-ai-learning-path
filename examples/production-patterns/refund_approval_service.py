"""Deterministic refund rules + asynchronous human approval with row locks and idempotency.

Runs fully offline with SQLite (stdlib). The pattern is the same with Postgres:
  sqlite3 "BEGIN IMMEDIATE"  ~  SELECT ... FOR UPDATE on the ticket and order rows.

Run:  python refund_approval_service.py
"""
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

REFUND_WINDOW = timedelta(days=7)


def connect(path: str = ":memory:") -> sqlite3.Connection:
    # One connection per thread/process; SQLite serializes writers across connections.
    conn = sqlite3.connect(path, isolation_level=None, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, payment_status TEXT,
                             refunded INTEGER DEFAULT 0, course_completed INTEGER DEFAULT 0,
                             purchased_at TEXT, amount INTEGER);
        CREATE TABLE tickets (id INTEGER PRIMARY KEY, customer_id INTEGER, order_id INTEGER,
                              status TEXT, refund_amount INTEGER, idempotency_key TEXT UNIQUE);
        CREATE TABLE audit (id INTEGER PRIMARY KEY, ticket_id INTEGER, actor TEXT,
                            action TEXT, detail TEXT, at TEXT);
        """
    )


@contextmanager
def write_txn(conn: sqlite3.Connection):
    """One serialized write transaction.

    BEGIN IMMEDIATE takes the database write lock up front, so a second approval waits
    until the first commits and then sees the new status. With Postgres you would instead
    lock the specific rows: SELECT ... FROM tickets WHERE id = %s FOR UPDATE.
    """
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except Exception:
        conn.execute("ROLLBACK")
        raise


def audit(conn, ticket_id, actor, action, detail=""):
    conn.execute("INSERT INTO audit (ticket_id, actor, action, detail, at) VALUES (?, ?, ?, ?, ?)",
                 (ticket_id, actor, action, detail, datetime.now(timezone.utc).isoformat()))


# --- deterministic rules ----------------------------------------------------
def evaluate_order(order: sqlite3.Row | None, now: datetime | None = None):
    """Return (eligible, reason, amount). Pure, unit-testable, no LLM involved."""
    now = now or datetime.now(timezone.utc)
    if order is None:
        return False, "Order not found for this customer.", 0
    if order["payment_status"] != "PAID":
        return False, "Order is not paid.", 0
    if order["refunded"]:
        return False, "Order was already refunded.", 0
    if order["course_completed"]:
        return False, "Course already completed.", 0
    purchased = datetime.fromisoformat(order["purchased_at"])
    if now - purchased > REFUND_WINDOW:
        return False, "Refund window of 7 days has passed.", 0
    if not order["amount"] or order["amount"] <= 0:
        return False, "Order amount is missing or invalid.", 0
    return True, "Eligible for refund.", order["amount"]


def find_order(conn, customer_id, order_id):
    # Ownership check: both ids must match, so guessing an order id is not enough.
    return conn.execute("SELECT * FROM orders WHERE id = ? AND customer_id = ?",
                        (order_id, customer_id)).fetchone()


# --- request path -----------------------------------------------------------
def create_refund_ticket(conn, customer_id, order_id, llm_recommendation, idempotency_key):
    """LLM recommends, rules decide. Returns (ticket_id, status)."""
    with write_txn(conn):
        existing = conn.execute("SELECT id, status FROM tickets WHERE idempotency_key = ?",
                                (idempotency_key,)).fetchone()
        if existing:  # retried request: return the same ticket instead of a duplicate
            return existing["id"], existing["status"]

        order = find_order(conn, customer_id, order_id)
        eligible, reason, amount = evaluate_order(order)
        if not eligible:
            status, refund_amount = "REFUND_NOT_ELIGIBLE", None
        elif (llm_recommendation.get("eligible") is True
              and llm_recommendation.get("refund_amount") == amount):
            status, refund_amount = "AWAITING_APPROVAL", amount
        else:
            status, refund_amount = "MANUAL_REVIEW", amount  # LLM disagrees with verified data

        cur = conn.execute(
            "INSERT INTO tickets (customer_id, order_id, status, refund_amount, idempotency_key)"
            " VALUES (?, ?, ?, ?, ?)",
            (customer_id, order_id, status, refund_amount, idempotency_key))
        ticket_id = cur.lastrowid
        audit(conn, ticket_id, "system", "created", f"{status}: {reason}")
        return ticket_id, status


# --- approval path ----------------------------------------------------------
class Conflict(Exception):
    """Maps to HTTP 409."""


def decide_refund(conn, ticket_id, approve: bool, admin: str):
    if not admin:
        raise PermissionError("admin authentication required")
    with write_txn(conn):  # serializes concurrent approvals
        ticket = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
        if ticket is None:
            raise LookupError("ticket not found")
        if ticket["status"] != "AWAITING_APPROVAL":
            raise Conflict(f"ticket is {ticket['status']}, not AWAITING_APPROVAL")

        if not approve:
            new_status = "REFUND_REJECTED"
        else:
            order = find_order(conn, ticket["customer_id"], ticket["order_id"])
            eligible, reason, amount = evaluate_order(order)  # re-validate at approval time
            if not eligible:
                new_status = "REFUND_NOT_ELIGIBLE"
            elif amount != ticket["refund_amount"]:
                new_status = "MANUAL_REVIEW"
            else:
                # Mark refunded inside the same transaction; a real gateway call
                # should carry its own idempotency key (e.g. f"refund-{ticket_id}").
                conn.execute("UPDATE orders SET refunded = 1 WHERE id = ?", (order["id"],))
                new_status = "REFUND_SIMULATED"
        conn.execute("UPDATE tickets SET status = ? WHERE id = ?", (new_status, ticket_id))
        audit(conn, ticket_id, admin, "approve" if approve else "reject", new_status)
        return new_status


def demo() -> None:
    import os
    import tempfile

    db_path = os.path.join(tempfile.mkdtemp(), "refunds.db")  # file DB so threads can share it
    conn = connect(db_path)
    init_db(conn)
    now = datetime.now(timezone.utc)
    conn.execute("INSERT INTO orders VALUES (1, 10, 'PAID', 0, 0, ?, 4999)",
                 ((now - timedelta(days=2)).isoformat(),))
    conn.execute("INSERT INTO orders VALUES (2, 11, 'PAID', 0, 0, ?, 2999)",
                 ((now - timedelta(days=20)).isoformat(),))

    rec_ok = {"eligible": True, "refund_amount": 4999}
    t1, s1 = create_refund_ticket(conn, 10, 1, rec_ok, idempotency_key="req-abc")
    t1b, s1b = create_refund_ticket(conn, 10, 1, rec_ok, idempotency_key="req-abc")  # retry
    print("ticket:", t1, s1, "| retry returned:", t1b, s1b)

    t2, s2 = create_refund_ticket(conn, 10, 2, rec_ok, idempotency_key="req-other-customer")
    print("other customer's order:", t2, s2)

    t3, s3 = create_refund_ticket(conn, 11, 2, rec_ok, idempotency_key="req-expired")
    print("expired window:", t3, s3)

    t4, s4 = create_refund_ticket(conn, 10, 1, {"eligible": True, "refund_amount": 9999}, "req-mismatch")
    print("LLM amount disagrees:", t4, s4)

    # Two admins approve the same ticket at the same moment.
    results = []

    def approve(admin):
        own = connect(db_path)  # each admin request uses its own connection
        try:
            results.append((admin, decide_refund(own, t1, True, admin)))
        except Conflict as e:
            results.append((admin, f"409 {e}"))

    threads = [threading.Thread(target=approve, args=(f"admin-{i}",)) for i in (1, 2)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    print("concurrent approvals:", sorted(results))

    try:
        decide_refund(conn, t1, True, "admin-3")
    except Conflict as e:
        print("third approval:", f"409 {e}")

    print("audit log:")
    for row in conn.execute("SELECT ticket_id, actor, action, detail FROM audit ORDER BY id"):
        print("  ", tuple(row))


if __name__ == "__main__":
    demo()
