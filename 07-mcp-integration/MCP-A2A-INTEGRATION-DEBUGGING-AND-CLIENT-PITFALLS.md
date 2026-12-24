# MCP & A2A Integration Debugging: Client Pitfalls, Orchestrator Grounding and Task Events

> Companion to [MCP Prompts, Resources & Subscriptions, A2A Agents, and A2A Authentication](MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md). That guide covers the protocol mechanics and security model from the Telusko sessions of 19–20 December 2026 (Parts 33 and 34). This one collects the **practical debugging knowledge and integration details** from the same sessions that the first guide does not cover: environment traps, client API asymmetries, subscription failure modes, the A2A event stream, orchestrator grounding, executor contracts, and reviewer-model choice. Full original notes: [Part 33](notes/TELUSKO-Part-33-MCP-Prompts-Resources-Subscriptions-A2A.md) · [Part 34](notes/TELUSKO-Part-34-A2A-Auth-and-LangSmith.md).

---

## 1. Environment trap: naming a project after a dependency

A project folder named `mcp` becomes a package named `mcp`, which shadows the `mcp` library it depends on. Imports resolve to your own empty package, and the resulting errors do not mention the name clash. The same happens with `crewai`, `openai`, `langchain`, `langgraph` or any other installed library name.

**Fix:** name projects `mcp_project`, `a2a_demo` and so on. To confirm shadowing:

```bash
python -c "import mcp, sys; print(mcp.__file__)"   # should point into site-packages, not ./mcp
```

Industry habit: keep project and module names distinct from dependencies, and pin versions in `pyproject.toml` / `uv.lock` so a working setup can be reproduced.

---

## 2. MCP client API asymmetries and discovery

With `langchain-mcp-adapters`, some operations are available directly on `MultiServerMCPClient` and others only on a session:

| Goal | Works | Does not work |
|------|-------|---------------|
| Fetch one prompt | `await client.get_prompt("notes", "explain_topic", arguments={...})` | — |
| List prompts | `async with client.session("notes") as s: await s.list_prompts()` | `client.get_prompts()` (does not exist) |
| List static resources | `await client.get_resources()` | — |
| List resource templates | `async with client.session("notes") as s: await s.list_resource_templates()` | `client.get_resources()` (returns static resources only) |
| Read a resource or a filled-in template | `await client.get_resources("notes", uris=["notes://1"])` | — |

Two consequences for debugging:

- A template such as `notes://{index}` **not appearing** in `get_resources()` is expected, not a server bug. List templates through the session.
- A filled-in template (`notes://1`) is read exactly like a static resource. The client does not need to know which handler matched.

Printing a resource response shows an object with URI, content and MIME type; `.as_string()` (or `result.contents[0].text` on a session read) gives the text.

**URI vs URL:** a URL is a full address with scheme and host. The resource URIs here (`notes://all`, `tasks://all`) are identifiers defined by the server; their schemes have no meaning outside it. Keep URI schemes stable, documented and unique per resource family, because clients and subscribers key on the exact string.

### Why a server ships prompts

The server author knows which phrasing works against their own tools and data. A server prompt hands that knowledge to clients instead of making each client invent its own wording. It is the same idea as a tool docstring one level up: the docstring tells the model *when* to call a tool, and a server prompt tells the client *how to ask well*.

**Security:** a prompt from a server you do not control is text your model will follow. Treat third-party prompts (and resource contents) as untrusted input, review them, and do not let them override system instructions or trigger privileged tools.

---

## 3. Subscription debugging: symptom to cause

The session hit several problems live. Each maps to a production lesson.

| Symptom | Cause seen or likely | Fix |
|---------|----------------------|-----|
| Subscribed, but no notification ever arrives | A typo in a name or URI on one side (happened live). A silent subscription looks identical to a broken one | Compare the URI strings on both sides exactly; add a test that subscribes, mutates and asserts a notification within a timeout |
| Notifications are sent but nothing prints | The client has no message handler | Pass `session_kwargs={"message_handler": on_server_message}`; the key name is fixed |
| Handler runs but ignores updates | Missing type checks; the handler receives every server message | Check `isinstance(message, ServerNotification)` and `isinstance(message.root, ResourceUpdatedNotification)`, then read `message.root.params.uri` |
| Error on a second client run | The same session subscribed twice; the demo list does not check duplicates | Store a `set` per URI, or make subscribe idempotent |
| Error on unsubscribe | `list.remove` on a session that is not subscribed | Check membership before removing |
| Notification for the wrong resource expected | Subscriptions are per URI: subscribing to `notes://all` never reports `tasks://all` changes | Subscribe to each URI you care about, or use a coarser collection URI |
| "No notification" read as "nothing changed" | Notifications are change hints, not delivery guarantees | Re-read on notification **and** refresh on reconnect or on a timer |

```python
subscribers: dict[str, set] = {"notes://all": set(), "tasks://all": set()}

@low_level_server.subscribe_resource()
async def on_subscribe(uri):
    key = str(uri)
    if key not in subscribers:
        raise ValueError(f"unknown resource: {key}")   # return an error instead of KeyError
    subscribers[key].add(low_level_server.request_context.session)   # set: idempotent

@low_level_server.unsubscribe_resource()
async def on_unsubscribe(uri):
    subscribers.get(str(uri), set()).discard(low_level_server.request_context.session)
```

Two design notes from the session worth keeping:

- **Nothing is automatic.** MCP does not watch your data. Whatever changes the data (a tool, a background job, a database trigger) must call the notify step.
- **`mcp._mcp_server` is private.** FastMCP has no decorator for subscribe/unsubscribe, so the demo reaches the low-level server through a private attribute. It works, but it can move between versions; pin the SDK version and cover it with a test.

A streaming (SSE) writer error also appeared live and was left unresolved in class. Treat unexplained transport errors in subscription demos as a reason to check SDK versions and connection lifetime, not as proof the protocol failed.

---

## 4. A2A server anatomy: capabilities vs skills, and the executor contract

**Capabilities are not skills.** A *skill* is a job the agent does (`get_weather`, `search_hotels`). A *capability* is a property of how it communicates, such as `streaming=True`. A caller reads both from the card.

**Discovery has a fixed address.** Every A2A agent serves its card at `/.well-known/agent-card.json` under its base URL. Given a base URL, a client knows where to look. If an A2A client cannot find an agent, open that path in a browser first: it separates "agent not running / wrong port" from "client bug".

**The executor is mostly bookkeeping.** In the weather agent, one line runs your agent (`graph.ainvoke(...)`); the rest creates the task, announces it, marks it working, attaches the answer and completes it. A2A wraps an agent you already built.

```python
class WeatherAgentExecutor(AgentExecutor):
    async def execute(self, context, event_queue):
        question = context.get_user_input()
        task = new_task_from_user_message(context.message)
        await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue, task.id, task.context_id)
        await updater.start_work()                       # WORKING
        try:
            result = await graph.ainvoke({"messages": [HumanMessage(question)]})
            answer = result["messages"][-1].content
        except Exception:
            await updater.failed()                       # don't leave the task WORKING forever
            raise
        await updater.add_artifact([new_text_part(answer)])
        await updater.complete()                         # COMPLETED

    async def cancel(self, context, event_queue):
        raise NotImplementedError                        # allowed if cancellation is unsupported
```

- **No artifact in the stream** usually means the executor never called `add_artifact` before `complete()`.
- **`cancel` is abstract**, so it must be implemented. Raising `NotImplementedError` is legitimate when the agent cannot stop work; implement real cancellation for long-running tasks.
- **The hotel agent** runs a CrewAI `Crew` where the weather agent calls `graph.ainvoke`. Everything around that line is identical, which is the point: the only shared dependency is the A2A SDK.

---

## 5. The A2A event stream

A streaming response for one question produces several events:

```mermaid
sequenceDiagram
    participant C as Travel Agent (A2A client)
    participant S as Weather Agent (A2A server)
    C->>S: message/send
    S-->>C: task (SUBMITTED)
    S-->>C: status update (WORKING)
    S-->>C: artifact update (the answer)
    S-->>C: status update (COMPLETED)
```

The client in the session keeps only the artifact:

```python
answer = ""
async for event in client.send_message(SendMessageRequest(message=message)):
    if event.HasField("artifact_update"):
        answer = get_artifact_text(event.artifact_update.artifact)
```

Production notes:

- **Do not assume exactly one artifact.** Accumulate artifacts (and artifact parts) instead of overwriting, or multi-part answers lose content.
- **Check terminal states.** If the stream ends in `FAILED`, `REJECTED`, `CANCELED` or `INPUT_REQUIRED`, an empty `answer` should not be passed to the orchestrator as if it were a result. Return a structured error the orchestrator's model can act on.
- **Streaming is advertised** by `capabilities.streaming`. With streaming off, the caller gets the final result without progress events; with it on, long-running agents can report progress.
- **Debug by printing every event** once, as the session suggests, so you have seen the task states go by.

---

## 6. Orchestrator grounding: the instruction that stops hallucinated delegation

The travel agent exposes the remote agents as ordinary tools. Giving a model tools does not make it use them. Without an explicit instruction, the travel agent answers from the model's own knowledge ("Paris is usually mild in December...") and never calls anyone.

```python
system_prompt = SystemMessage(
    "You are a travel agent. You don't know the weather or hotels yourself. "
    "Always ask the other agents with your tools."
)
```

Industry practice:

- State which knowledge the orchestrator **does not** have and **must** obtain through tools.
- **Verify with traces:** count how often the expected remote agent was called for questions that need it. A grounding failure is invisible in the final text if the guess sounds plausible.
- Evaluate on a golden set that includes multi-part questions (weather **and** hotels), and check both calls happened and both answers were combined.
- Test the negative case from the session: remove the instruction and confirm the agent starts answering from memory. That proves the instruction is doing the work.

---

## 7. Auth edge cases from Part 34

- **The key decides, the self-declared name does not.** The executor reads `context.call_context.user.user_name` but never uses it. A caller that presents itself as the reader while sending the booker's key can book. That is consistent with key-based auth (the key is the credential; the name is a label), but if identity matters (per-client quotas, audit, tenant isolation), derive it from the verified key on the server and never from client-supplied text.
- **Where keys live.** The demo uses a JSON file of SHA-256 hashes. Production uses a database or secrets manager, or signed tokens (JWT) that carry scopes, with rotation and expiry.
- **Classifying the request.** Choosing the required scope by checking whether the message starts with "book" is brittle. Use a structured request with an explicit skill or operation field, or authorize at the point where the side effect happens (inside the booking operation), not on the wording of the message.

---

## 8. Reviewer agents and model diversity

A class question asked why a reviewer agent should use a different model. A model that produced an answer is poorly placed to find its own mistakes, and models from the same family tend to share blind spots. Using a different model (or at least a different prompt and role) for review reduces correlated errors. With open-weight models this is easy and free: for example, generate with Groq `llama-3.3-70b-versatile` and review with a Qwen or Gemma model served locally through Hugging Face, Ollama or vLLM. Keep deterministic checks (schema validation, tests, rule checks) as the final gate regardless of which model reviews.

---

## 9. Consolidated error table

| Symptom | Cause | Fix |
|---------|-------|-----|
| Imports break in a fresh project | Project named after a dependency (`mcp`) | Rename the project |
| `client.get_prompts()` does not exist | Listing is only on the session | Open a session, call `list_prompts()` |
| Template missing from resource list | `get_resources()` returns static resources only | `list_resource_templates()` on a session |
| Resource prints as an object | Printed the response, not the text | `.as_string()` or `.contents[0].text` |
| Subscribed, no notification | Often a URI typo | Compare URIs on both sides |
| Notifications arrive, nothing prints | No `message_handler` | Set it in `session_kwargs` |
| Error on second client run | Session already subscribed | Restart server or make subscribe idempotent |
| A2A client cannot find agent | Agent not running or wrong port | Start remote agents first; open `/.well-known/agent-card.json` |
| Orchestrator answers without calling anyone | Missing grounding instruction | Tell it what it does not know and must fetch via tools |
| No artifact in event stream | Executor never added an artifact | Call `add_artifact` before `complete()` |
| Task state lost after restart | `InMemoryTaskStore` | Use a persistent task store |
| `cancel` raises | Deliberately not implemented | Implement if the agent can stop work |
| Wrong client name still authorized | Only scopes are checked | Check server-derived identity if it matters |

---

## 10. Interview questions

See [Part J of the debugging scenarios](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-j--llm-observability-tracing--monitoring-and-mcp--a2a-integration-debugging).

---

## 11. Code lab: robust event handling and orchestrator grounding

### 11.1 Accumulate artifacts and check the terminal state

```python
from a2a.helpers import get_artifact_text, get_message_text
from a2a.types import TaskState

TERMINAL = {"TASK_STATE_COMPLETED", "TASK_STATE_FAILED", "TASK_STATE_REJECTED",
            "TASK_STATE_CANCELED", "TASK_STATE_INPUT_REQUIRED"}

async def call_remote_agent(client, request) -> dict:
    artifacts, terminal, note = [], None, ""
    async for event in client.send_message(request):
        if event.HasField("artifact_update"):
            artifacts.append(get_artifact_text(event.artifact_update.artifact))
        elif event.HasField("status_update"):
            st = event.status_update.status
            terminal = TaskState.Name(st.state)
            note = get_message_text(st.message) if st.HasField("message") else note
        elif event.HasField("task"):
            terminal = TaskState.Name(event.task.status.state)

    if terminal != "TASK_STATE_COMPLETED":
        # Give the orchestrator a structured error it can act on, not an empty answer.
        return {"ok": False, "state": terminal, "error": note or "remote task did not complete"}
    return {"ok": True, "answer": "\n".join(artifacts)}
```

### 11.2 Orchestrator grounding with an open-weight model

```python
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0).bind_tools(tools)  # tools wrap A2A calls

system_prompt = SystemMessage(
    "You are a travel agent. You don't know the weather or hotels yourself. "
    "Always ask the other agents with your tools. If a tool returns an error, say so; do not guess."
)

def call_llm(state: MessagesState):
    return {"messages": [llm.invoke([system_prompt] + state["messages"])]}

builder = StateGraph(MessagesState)
builder.add_node("llm", call_llm)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "llm")
builder.add_conditional_edges("llm", tools_condition)
builder.add_edge("tools", "llm")
graph = builder.compile()
```

To verify grounding, inspect the returned messages for `ToolMessage`s from each expected remote agent, or filter traces by tool name.

### 11.3 Checking which agents were actually called

```python
from langchain_core.messages import ToolMessage

def agents_called(messages) -> set[str]:
    return {m.name for m in messages if isinstance(m, ToolMessage)}

result = await graph.ainvoke({"messages": [HumanMessage("Going to Goa: weather and where to stay?")]})
missing = {"ask_weather_agent", "ask_hotel_agent"} - agents_called(result["messages"])
assert not missing, f"orchestrator skipped: {missing}"
```

## 12. Key takeaways

- Most "protocol" failures in the session were environment or naming problems: project names, URI typos, missing handlers.
- Listing prompts and templates needs a session; reading a filled-in template does not.
- Subscriptions are per URI, notifications are hints, and nothing notifies unless your code does.
- An A2A stream has progress events and a terminal state; handle both.
- Giving an orchestrator tools does not make it use them: instruct it and verify with traces.
- In key-based auth the key decides; self-declared names are labels.

## 13. Common mistakes

- Naming a project after a dependency.
- Assuming `get_resources()` lists templates.
- Keeping only the last artifact, or returning an empty answer when the task failed or was rejected.
- Omitting the grounding instruction and trusting a plausible answer.
- Authorizing on message wording ("starts with book") instead of an explicit operation.
