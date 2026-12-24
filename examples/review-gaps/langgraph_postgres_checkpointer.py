"""LangGraph Postgres checkpointer: durable threads that survive restarts.

Needs:  pip install langgraph-checkpoint-postgres "psycopg[binary]"
        a running Postgres, e.g.
        docker run -d --name lg-pg -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:17
Env:    DATABASE_URL (default: postgresql://postgres:postgres@127.0.0.1:5432/postgres)

Run:  python langgraph_postgres_checkpointer.py
"""
import operator
import os
from typing import Annotated, TypedDict

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

DB_URI = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@127.0.0.1:5432/postgres")


class State(TypedDict, total=False):
    request: str
    log: Annotated[list[str], operator.add]
    approved: bool


def receive(state: State):
    return {"log": [f"received: {state['request']}"]}


def approve(state: State):
    answer = interrupt({"approve request?": state["request"]})
    return {"approved": answer == "yes", "log": [f"human answered: {answer}"]}


def finish(state: State):
    return {"log": ["executed" if state["approved"] else "cancelled"]}


builder = StateGraph(State)
builder.add_node("receive", receive)
builder.add_node("approve", approve)
builder.add_node("finish", finish)
builder.add_edge(START, "receive")
builder.add_edge("receive", "approve")
builder.add_edge("approve", "finish")
builder.add_edge("finish", END)


def main():
    config = {"configurable": {"thread_id": "ticket-42"}}

    # First "process": start the run and pause at the interrupt.
    with PostgresSaver.from_conn_string(DB_URI) as saver:
        saver.setup()  # creates checkpoint tables; run once per database
        graph = builder.compile(checkpointer=saver)
        paused = graph.invoke({"request": "refund order 7"}, config)
        print("paused with:", [i.value for i in paused["__interrupt__"]])

    # Second "process": reconnect and resume the same thread.
    with PostgresSaver.from_conn_string(DB_URI) as saver:
        graph = builder.compile(checkpointer=saver)
        print("next node:", graph.get_state(config).next)
        done = graph.invoke(Command(resume="yes"), config)
        print("log:", done["log"])
        print("checkpoints:", len(list(graph.get_state_history(config))))


if __name__ == "__main__":
    main()
