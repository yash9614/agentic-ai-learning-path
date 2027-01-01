"""Offline LangGraph and pricing example for the Codebasics interview questions.

Run with: uv run --locked python support_demo.py
All orders, prices and tax rates are synthetic. No API key is needed.
Optional live pricing agent: uv run --locked python support_demo.py --live
(reads GROQ_API_KEY from the environment).
"""

from __future__ import annotations

import argparse
import json
import math
import os
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Annotated, Any, Literal, TypedDict

from langchain.agents import create_agent
from langchain.tools import ToolRuntime, tool
from langchain_core.documents import Document
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.runtime import Runtime
from langgraph.types import Command, interrupt
from langsmith import traceable

CENT = Decimal("0.01")

# Synthetic data only. Each order belongs to one customer.
ORDERS = {
    "A-100": {
        "customer": "alice",
        "status": "shipped",
        "items": [(Decimal("499.50"), 2), (Decimal("201.00"), 1)],
        "discount": Decimal("100.00"),
        "tax_rate": Decimal("0.18"),
    },
    "B-200": {
        "customer": "bob",
        "status": "processing",
        "items": [(Decimal("750.00"), 1)],
        "discount": Decimal("0.00"),
        "tax_rate": Decimal("0.18"),
    },
}

FAQ = "You can return most items within 7 days of delivery."


@dataclass(frozen=True)
class UserContext:
    """Trusted identity supplied by the server after authentication."""

    customer: str
    is_reviewer: bool = False


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def find_order(order_id: str, customer: str) -> dict | None:
    order = ORDERS.get(order_id)
    # Same result for a missing order and another customer's order.
    if order is None or order["customer"] != customer:
        return None
    return order


@traceable(name="compute_order_total")
def compute_order_total(order_id: str, customer: str) -> dict[str, str] | None:
    order = find_order(order_id, customer)
    if order is None:
        return None
    subtotal = money(sum((price * qty for price, qty in order["items"]), Decimal("0")))
    discount = money(order["discount"])
    taxable = subtotal - discount
    tax = money(taxable * order["tax_rate"])
    return {
        "currency": "INR",
        "subtotal": str(subtotal),
        "discount": str(discount),
        "tax": str(tax),
        "total": str(money(taxable + tax)),
    }


@tool
def get_order_total(order_id: str, runtime: ToolRuntime[UserContext]) -> str:
    """Return the authoritative subtotal, discount, tax and total for the customer's order."""
    result = compute_order_total(order_id, runtime.context.customer)
    if result is None:
        return "No order found for this customer."
    return json.dumps(result)


def build_pricing_agent(model, checkpointer=None):
    return create_agent(
        model,
        tools=[get_order_total],
        system_prompt=(
            "For order totals, always call get_order_total with the order ID. "
            "Report the returned amounts exactly. If the order ID is missing, ask for it."
        ),
        context_schema=UserContext,
        checkpointer=checkpointer,
    )


class ScriptedModel(BaseChatModel):
    """Deterministic stand-in for an LLM, used only by the offline demo."""

    order_id: str = "A-100"

    @property
    def _llm_type(self) -> str:
        return "scripted-offline"

    def bind_tools(self, tools: Any, **kwargs: Any):
        return self

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs) -> ChatResult:
        last = messages[-1]
        if isinstance(last, ToolMessage):
            reply = AIMessage(content=str(last.content))
        else:
            reply = AIMessage(
                content="",
                tool_calls=[{"name": "get_order_total", "args": {"order_id": self.order_id}, "id": "call-1"}],
            )
        return ChatResult(generations=[ChatGeneration(message=reply)])


class SupportState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    question: str
    order_id: str
    intent: str
    confidence: float
    draft: str
    grounded: bool
    escalate_reason: str
    answer: str
    status: str


@traceable(name="classify_question")
def classify_keywords(question: str) -> tuple[str, float]:
    """Offline stand-in for structured-output classification."""
    q = question.lower()
    if "human" in q:
        return "human", 1.0
    if "order" in q or "where is" in q:
        return "order", 0.95
    if "return" in q:
        return "faq", 0.95
    if "warranty" in q:
        return "faq", 0.95
    return "unknown", 0.2



def _valid_confidence(confidence: object) -> bool:
    """True only for a finite number in the closed interval 0 to 1."""
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        return False
    value = float(confidence)
    return math.isfinite(value) and 0.0 <= value <= 1.0


def make_support_graph(checkpointer=None, classifier=classify_keywords):
    def classify(state: SupportState) -> dict:
        try:
            intent, confidence = classifier(state["question"])
        except Exception:
            return {"intent": "unknown", "confidence": 0.0, "escalate_reason": "classification failed"}
        if not _valid_confidence(confidence):
            return {
                "intent": intent if isinstance(intent, str) else "unknown",
                "confidence": 0.0,
                "escalate_reason": "invalid classifier confidence",
            }
        if intent == "human":
            return {"intent": intent, "confidence": confidence, "escalate_reason": "customer asked for a human"}
        if confidence < 0.7 or intent not in {"faq", "order"}:
            return {"intent": intent, "confidence": confidence, "escalate_reason": "low-confidence or unknown intent"}
        return {"intent": intent, "confidence": confidence, "escalate_reason": ""}

    def route_intent(state: SupportState) -> Literal["faq", "order", "review"]:
        if state.get("escalate_reason"):
            return "review"
        return "faq" if state["intent"] == "faq" else "order"

    @traceable(name="search_faq", run_type="retriever")
    def retrieve_faq(question: str) -> list[Document]:
        if "return" in question.lower():
            return [Document(page_content=FAQ, metadata={"source": "support-faq"})]
        return []

    def faq(state: SupportState) -> dict:
        docs = retrieve_faq(state["question"])
        evidence = docs[0].page_content if docs else ""
        if not evidence:
            return {"draft": "", "grounded": False, "escalate_reason": "no supporting FAQ"}
        return {"draft": evidence, "grounded": True}

    def order(state: SupportState, runtime: Runtime[UserContext]) -> dict:
        found = find_order(state.get("order_id", ""), runtime.context.customer)
        if found is None:
            return {"draft": "", "grounded": False, "escalate_reason": "order not found"}
        return {"draft": f"Order {state['order_id']} is {found['status']}.", "grounded": True}

    def route_answer(state: SupportState) -> Literal["send", "review"]:
        if state.get("escalate_reason") or not state.get("grounded", False):
            return "review"
        return "send"

    def review(state: SupportState) -> dict:
        decision = interrupt(
            {
                "reason": state.get("escalate_reason", ""),
                "question": state["question"],
            }
        )
        return {"draft": str(decision), "grounded": True}

    def send(state: SupportState) -> dict:
        return {
            "answer": state["draft"],
            "status": "answered",
            "messages": [AIMessage(content=state["draft"])],
        }

    g = StateGraph(SupportState, context_schema=UserContext)
    g.add_node("classify", classify)
    g.add_node("faq", faq)
    g.add_node("order", order)
    g.add_node("review", review)
    g.add_node("send", send)
    g.add_edge(START, "classify")
    g.add_conditional_edges("classify", route_intent)
    g.add_conditional_edges("faq", route_answer)
    g.add_conditional_edges("order", route_answer)
    g.add_edge("review", "send")
    g.add_edge("send", END)
    return g.compile(checkpointer=checkpointer if checkpointer is not None else InMemorySaver())


class SupportService:
    """Server-side ownership checks around the graph."""

    def __init__(self, checkpointer=None):
        self.graph = make_support_graph(checkpointer)
        self.owners: dict[str, str] = {}

    def _config(self, thread_id: str) -> dict:
        return {
            "configurable": {"thread_id": thread_id},
            "recursion_limit": 10,
            "tags": ["support-demo"],
            "metadata": {"prompt_version": "v1"},
        }

    def ask(self, user: UserContext, thread_id: str, question: str, order_id: str = "") -> dict:
        owner = self.owners.setdefault(thread_id, user.customer)
        if owner != user.customer:
            raise PermissionError("This conversation belongs to another customer.")
        config = self._config(thread_id)
        if self.graph.get_state(config).next:
            raise RuntimeError("This conversation is waiting for human review.")
        # Reset per-turn fields so a previous turn cannot leak into this one.
        state: SupportState = {
            "messages": [HumanMessage(content=question)],
            "question": question,
            "order_id": order_id,
            "intent": "",
            "confidence": 0.0,
            "draft": "",
            "grounded": False,
            "escalate_reason": "",
            "answer": "",
            "status": "running",
        }
        return self.graph.invoke(state, config, context=user)

    def resolve(self, reviewer: UserContext, thread_id: str, reply: str) -> dict:
        if not reviewer.is_reviewer:
            raise PermissionError("Only a support reviewer can resolve this case.")
        if thread_id not in self.owners:
            raise KeyError("Unknown conversation.")
        config = self._config(thread_id)
        if not self.graph.get_state(config).next:
            raise RuntimeError("No pending review.")
        # An empty or whitespace-only reply is not an answer. Reject it before
        # resuming so the interrupt stays pending and the case remains escalated.
        if not isinstance(reply, str) or not reply.strip():
            raise ValueError("Reviewer reply is empty. The case stays escalated.")
        context = UserContext(customer=self.owners[thread_id])
        return self.graph.invoke(Command(resume=reply), config, context=context)


def expect_error(error: type[Exception], fn, *args) -> None:
    try:
        fn(*args)
    except error:
        return
    raise AssertionError(f"Expected {error.__name__}")


def run_offline() -> None:
    from langsmith import tracing_context

    with tracing_context(enabled=False):
        alice, bob = UserContext("alice"), UserContext("bob")
        agent = build_pricing_agent(ScriptedModel())
        schema = get_order_total.tool_call_schema.model_json_schema()
        assert set(schema["properties"]) == {"order_id"}, schema

        result = agent.invoke({"messages": [HumanMessage("What is the total for A-100?")]}, context=alice)
        totals = json.loads(result["messages"][-1].content)
        assert totals == {
            "currency": "INR",
            "subtotal": "1200.00",
            "discount": "100.00",
            "tax": "198.00",
            "total": "1298.00",
        }, totals
        print("Pricing:", totals)

        denied = agent.invoke({"messages": [HumanMessage("What is the total for A-100?")]}, context=bob)
        assert denied["messages"][-1].content == "No order found for this customer."
        assert money(Decimal("1.005")) == Decimal("1.01")

        service = SupportService()
        faq_result = service.ask(alice, "alice-1", "What is your return policy?")
        assert faq_result["answer"] == FAQ
        print("FAQ:", faq_result["answer"])

        order_result = service.ask(alice, "alice-1", "Where is my order?", "A-100")
        assert order_result["answer"] == "Order A-100 is shipped."
        assert len(order_result["messages"]) == 4
        print("Order:", order_result["answer"])

        other = service.ask(bob, "bob-1", "Where is my order?", "B-200")
        assert other["answer"] == "Order B-200 is processing."

        paused = service.ask(alice, "alice-1", "Something weird happened.")
        assert "__interrupt__" in paused
        print("Paused:", paused["__interrupt__"][0].value["reason"])

        expect_error(PermissionError, service.ask, bob, "alice-1", "What is your return policy?")
        expect_error(PermissionError, service.resolve, bob, "alice-1", "Tampered reply")
        expect_error(RuntimeError, service.ask, alice, "alice-1", "What is your return policy?")

        reviewer = UserContext("support-1", is_reviewer=True)
        resumed = service.resolve(reviewer, "alice-1", "A support specialist has checked your case.")
        assert resumed["answer"] == "A support specialist has checked your case."
        print("Resumed:", resumed["answer"])
        expect_error(RuntimeError, service.resolve, reviewer, "alice-1", "Duplicate reply")

        for thread, question, order_id in [
            ("t1", "Where is my order?", "B-200"),
            ("t2", "What does the warranty cover?", ""),
            ("t3", "I want a human", ""),
        ]:
            assert "__interrupt__" in service.ask(alice, thread, question, order_id)

        assert service.graph.get_state(service._config("bob-1")).values["answer"] == "Order B-200 is processing."

    def broken(_: str) -> tuple[str, float]:
        raise ValueError("invalid classifier output")

    with tracing_context(enabled=False):
        broken_graph = make_support_graph(classifier=broken)
        out = broken_graph.invoke(
            {"messages": [], "question": "hello"},
            {"configurable": {"thread_id": "broken"}},
            context=UserContext("alice"),
        )
        assert out["__interrupt__"][0].value["reason"] == "classification failed"
    print("All offline checks passed.")


def run_live() -> None:
    if not os.getenv("GROQ_API_KEY"):
        raise SystemExit("Set GROQ_API_KEY to run the live pricing agent.")
    from langchain_groq import ChatGroq

    model = ChatGroq(model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"), temperature=0)
    agent = build_pricing_agent(model)
    result = agent.invoke(
        {"messages": [HumanMessage("What is the total for order A-100, including tax?")]},
        {"recursion_limit": 10},
        context=UserContext("alice"),
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Run the pricing agent with Groq")
    if parser.parse_args().live:
        run_live()
    else:
        run_offline()
