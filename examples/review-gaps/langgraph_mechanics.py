"""LangGraph mechanics lab: parallel + reducer, Send map-reduce, subgraphs,
Command(goto=...), interrupt/resume, SQLite checkpoints, sync and async streaming.

Runs fully offline (no LLM, no API keys). Run:  python langgraph_mechanics.py
"""
import asyncio
import operator
import sqlite3
import tempfile
from pathlib import Path
from typing import Annotated, TypedDict

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, Send, interrupt


# 1. Parallel fan-out with a reducer -----------------------------------------
class ResearchState(TypedDict, total=False):
    topic: str
    findings: Annotated[list[str], operator.add]   # reducer merges parallel writes


def start_research(state: ResearchState):
    return {}


def search_docs(state: ResearchState):
    return {"findings": [f"docs about {state['topic']}"]}


def search_web(state: ResearchState):
    return {"findings": [f"web results about {state['topic']}"]}


def summarize(state: ResearchState):
    return {"findings": [f"summary of {len(state['findings'])} findings"]}


def build_parallel():
    g = StateGraph(ResearchState)
    g.add_node("start_research", start_research)
    g.add_node("search_docs", search_docs)
    g.add_node("search_web", search_web)
    g.add_node("summarize", summarize)
    g.add_edge(START, "start_research")
    g.add_edge("start_research", "search_docs")   # fan-out
    g.add_edge("start_research", "search_web")
    g.add_edge("search_docs", "summarize")        # join waits for both
    g.add_edge("search_web", "summarize")
    g.add_edge("summarize", END)
    return g.compile()


# 2. Send: dynamic map-reduce ------------------------------------------------
class MapState(TypedDict, total=False):
    items: list[str]
    results: Annotated[list[str], operator.add]


class WorkerState(TypedDict):
    item: str


def fan_out(state: MapState):
    # Number of workers is only known at run time.
    return [Send("worker", {"item": i}) for i in state["items"]]


def worker(state: WorkerState):
    return {"results": [state["item"].upper()]}


def build_map_reduce():
    g = StateGraph(MapState)
    g.add_node("worker", worker)
    g.add_conditional_edges(START, fan_out, ["worker"])
    g.add_edge("worker", END)
    return g.compile()


# 3. Subgraph attached as a node ---------------------------------------------
class SubState(TypedDict, total=False):
    text: str
    words: int


def count_words(state: SubState):
    return {"words": len(state["text"].split())}


class ParentState(TypedDict, total=False):
    text: str
    words: int
    label: str


def label(state: ParentState):
    return {"label": "long" if state["words"] > 5 else "short"}


def build_subgraph():
    sub = StateGraph(SubState)
    sub.add_node("count_words", count_words)
    sub.add_edge(START, "count_words")
    sub.add_edge("count_words", END)

    parent = StateGraph(ParentState)
    parent.add_node("analyze", sub.compile())   # compiled subgraph as a node (shared keys)
    parent.add_node("label", label)
    parent.add_edge(START, "analyze")
    parent.add_edge("analyze", "label")
    parent.add_edge("label", END)
    return parent.compile()


# 4. Command(goto=...) routing + update ---------------------------------------
class RouteState(TypedDict, total=False):
    score: int
    attempts: int
    status: str


def evaluate(state: RouteState) -> Command:
    attempts = state.get("attempts", 0) + 1
    if state["score"] >= 8 or attempts >= 3:
        return Command(update={"attempts": attempts, "status": "done"}, goto="finish")
    return Command(update={"attempts": attempts, "score": state["score"] + 3}, goto="evaluate")


def finish(state: RouteState):
    return {}


def build_command():
    g = StateGraph(RouteState)
    g.add_node("evaluate", evaluate, destinations=("evaluate", "finish"))
    g.add_node("finish", finish)
    g.add_edge(START, "evaluate")
    g.add_edge("finish", END)
    return g.compile()


# 5. interrupt / resume with a durable SQLite checkpointer ---------------------
class ApprovalState(TypedDict, total=False):
    action: str
    approved: bool
    status: str


def ask(state: ApprovalState):
    answer = interrupt({"approve?": state["action"]})
    return {"approved": str(answer).lower() == "yes"}


def act(state: ApprovalState):
    return {"status": "executed" if state["approved"] else "cancelled"}


def build_hitl(checkpointer):
    g = StateGraph(ApprovalState)
    g.add_node("ask", ask)
    g.add_node("act", act)
    g.add_edge(START, "ask")
    g.add_edge("ask", "act")
    g.add_edge("act", END)
    return g.compile(checkpointer=checkpointer)


# 6. Streaming ----------------------------------------------------------------
async def stream_async(graph, payload):
    out = []
    async for mode, chunk in graph.astream(payload, stream_mode=["updates", "values"]):
        out.append((mode, chunk))
    return out


def main():
    par = build_parallel()
    print("1 parallel+reducer:", par.invoke({"topic": "LangGraph"})["findings"])

    mr = build_map_reduce()
    print("2 Send map-reduce:", sorted(mr.invoke({"items": ["a", "b", "c"]})["results"]))

    sg = build_subgraph()
    print("3 subgraph:", sg.invoke({"text": "one two three four five six"}))

    cmd = build_command()
    print("4 Command goto:", cmd.invoke({"score": 2}))

    db = Path(tempfile.mkdtemp()) / "checkpoints.sqlite"
    config = {"configurable": {"thread_id": "approval-1"}}
    with SqliteSaver.from_conn_string(str(db)) as saver:
        hitl = build_hitl(saver)
        paused = hitl.invoke({"action": "send email"}, config)
        print("5 paused:", [i.value for i in paused["__interrupt__"]])
    # Re-open the database: the paused run survives a "restart".
    with SqliteSaver.from_conn_string(str(db)) as saver:
        hitl = build_hitl(saver)
        print("5 next after restart:", hitl.get_state(config).next)
        done = hitl.invoke(Command(resume="yes"), config)
        print("5 resumed:", done["status"])
        history = list(hitl.get_state_history(config))
        print("5 checkpoints saved:", len(history))

    print("6 sync stream updates:")
    for chunk in par.stream({"topic": "streaming"}, stream_mode="updates"):
        print("   ", chunk)
    events = asyncio.run(stream_async(par, {"topic": "async"}))
    print("6 async stream parts:", [m for m, _ in events])
    tokens = []
    for mode, chunk in par.stream({"topic": "multi"}, stream_mode=["updates"]):
        tokens.append(mode)
    print("6 multi-mode yields (mode, chunk) tuples:", set(tokens))


if __name__ == "__main__":
    main()
