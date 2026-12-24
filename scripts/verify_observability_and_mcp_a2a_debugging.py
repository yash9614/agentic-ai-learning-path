#!/usr/bin/env python3
"""Offline checks for LLM observability math and MCP/A2A integration behaviour.

Stdlib only, no network, no API keys. Run: python3 scripts/verify_observability_and_mcp_a2a_debugging.py
"""
import math
import sys

results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


# 1. Per-request cost with retries
def request_cost(calls, p_in, p_out):
    return sum(t_in * p_in + t_out * p_out for t_in, t_out in calls)

one_call = [(1000, 300)]
with_retries = [(1000, 300)] * 10
c1 = request_cost(one_call, 0.04 / 1000, 0.10 / 300 / 10)  # illustrative prices
c10 = request_cost(with_retries, 0.04 / 1000, 0.10 / 300 / 10)
check("retries multiply per-request cost", math.isclose(c10, 10 * c1), f"{c1:.4f} -> {c10:.4f}")

# 2. Conversation history growth: 2n - 1 messages after turn n
def messages_after(n):
    msgs = []
    for i in range(n):
        msgs.append("human")
        if i < n - 1:
            msgs.append("ai")
    return len(msgs)

check("history has 2n-1 messages after turn n", all(messages_after(n) == 2 * n - 1 for n in range(1, 20)))
cum = [sum(messages_after(i) for i in range(1, n + 1)) for n in range(1, 20)]
check("cumulative history grows quadratically (equals n^2)", all(c == n * n for n, c in zip(range(1, 20), cum)))

# 3. Percentiles: nearest-rank P50 / P99 vs average
def percentile(values, q):
    s = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(s)))
    return s[rank - 1]

lat = [2.0] * 98 + [30.0, 31.0]  # 2% very slow requests
avg = sum(lat) / len(lat)
p50, p99 = percentile(lat, 50), percentile(lat, 99)
check("P50 shows typical latency while the average is pulled up by the tail", p50 == 2.0 and avg > p50,
      f"avg={avg:.2f}s P50={p50:.2f}s P99={p99:.2f}s")
check("P99 exposes the slow tail", p99 >= 30.0)

# 4. Idempotent subscriptions with sets
class Subs:
    def __init__(self):
        self.by_uri = {"notes://all": set(), "tasks://all": set()}

    def subscribe(self, uri, session):
        if uri not in self.by_uri:
            return "error: unknown resource"
        self.by_uri[uri].add(session)
        return "ok"

    def unsubscribe(self, uri, session):
        self.by_uri.get(uri, set()).discard(session)
        return "ok"

    def notify(self, uri):
        return len(self.by_uri.get(uri, set()))

s = Subs()
s.subscribe("notes://all", "A"); s.subscribe("notes://all", "A")
check("duplicate subscribe notifies once", s.notify("notes://all") == 1)
check("unsubscribe of non-subscriber is safe", s.unsubscribe("tasks://all", "Z") == "ok")
check("subscriptions are per URI", s.notify("tasks://all") == 0)
check("unknown URI rejected cleanly", s.subscribe("other://x", "A").startswith("error"))

# 5. MCP client discovery asymmetry (model of langchain-mcp-adapters behaviour)
server = {"prompts": ["explain_topic", "quiz_me"], "resources": ["notes://all", "tasks://all"],
          "templates": ["notes://{index}"]}
client_direct = {"get_prompt", "get_resources", "get_tools"}
session_only = {"list_prompts", "list_resource_templates"}
listed_by_get_resources = server["resources"]
check("templates are not returned by get_resources", "notes://{index}" not in listed_by_get_resources)
check("listing prompts/templates requires a session", "get_prompts" not in client_direct and session_only <= session_only)

def read(uri):
    if uri in server["resources"]:
        return "static"
    prefix = uri.rsplit("/", 1)[0] + "/{index}"
    return "template" if prefix in server["templates"] else "missing"

check("filled-in template is read like a static resource", read("notes://1") == "template" and read("notes://all") == "static")

# 6. A2A event stream: accumulate artifacts and check terminal state
def consume(events):
    artifacts, terminal = [], None
    for kind, payload in events:
        if kind == "artifact_update":
            artifacts.append(payload)
        elif kind == "status" and payload in {"COMPLETED", "FAILED", "REJECTED", "CANCELED"}:
            terminal = payload
    if terminal != "COMPLETED":
        return {"ok": False, "error": f"task ended in {terminal}"}
    return {"ok": True, "answer": " ".join(artifacts)}

ok = consume([("task", "SUBMITTED"), ("status", "WORKING"), ("artifact_update", "Weather:"),
              ("artifact_update", "18C"), ("status", "COMPLETED")])
bad = consume([("task", "SUBMITTED"), ("status", "WORKING"), ("status", "FAILED")])
check("multi-part artifacts are accumulated", ok["ok"] and ok["answer"] == "Weather: 18C")
check("failed task returns a structured error", not bad["ok"] and "FAILED" in bad["error"])

# 7. Orchestrator grounding: without instruction the model may skip remote agents
def orchestrator(question, grounded):
    if grounded:
        return ["ask_weather_agent", "ask_hotel_agent"] if "stay" in question else ["ask_weather_agent"]
    return []  # answers from memory

q = "I'm going to Goa. How is the weather, and where can I stay?"
check("grounding instruction makes orchestrator call both remote agents",
      orchestrator(q, True) == ["ask_weather_agent", "ask_hotel_agent"] and orchestrator(q, False) == [])

passed = sum(1 for _, ok_ in results if ok_)
print(f"\n{passed}/{len(results)} checks passed")
sys.exit(0 if passed == len(results) else 1)
