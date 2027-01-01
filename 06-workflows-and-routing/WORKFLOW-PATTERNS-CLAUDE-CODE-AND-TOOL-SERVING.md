# Bootcamp Workflow Patterns, Claude Code Agents & Tool Serving

> Synthesized from previously unexplored bootcamp dump material: `4- Workflows/` (`1-prompting_chaining`, `2-parallelization`, `3-Routing`, `4-orchestrator-worker`, `5-Evaluator-optimizer`), `24-28+Workflows.pdf`, `13.1-Router+.pdf`, the `claudecode/` folder (`CLAUDE.md`, `README.md`, `.claude/agents`, `.claude/skills`, `.claude/settings.json`, hooks, `my-first-plugin/`, `blog_multi_agent_systems.md`, `updatedlangchain/7-vectorlessrag.ipynb`, `vibe_training_demo.ipynb`), `claude.pdf`, `mcplanggraph/`, and `lcel/` (LangServe). The workflow notebooks use **Groq** (`ChatGroq`).

---

## 1. The Five Workflow Patterns (`4- Workflows/`)

```mermaid
flowchart TB
    subgraph PC["1 Prompt chaining"]
        A1["LLM call"] --> G{"gate"} -- pass --> A2["LLM call"] --> A3["LLM call"]
        G -- fail --> AX["exit / fix"]
    end
    subgraph PL["2 Parallelization"]
        S2["START"] --> C1["character"] & C2["premise"] & C3["setting"]
        C1 & C2 & C3 --> CB["combine"]
    end
    subgraph RT["3 Routing"]
        R0["llm_call_router"] --> R1["llm_call_1"] & R2["llm_call_2"] & R3["llm_call_3"]
    end
    subgraph OW["4 Orchestrator-worker"]
        O0["orchestrator<br/>(planner)"] -- "Send per section" --> W1["worker"] & W2["worker"] & W3["worker"]
        W1 & W2 & W3 --> SY["synthesizer"]
    end
    subgraph EO["5 Evaluator-optimizer"]
        GEN["generator"] --> EV["evaluator"]
        EV -- "Rejected + Feedback" --> GEN
        EV -- "Accepted" --> ENDX["END"]
    end
```

### 1. Prompt chaining
*Multiple prompts are sequenced together to guide a model through a complex task, breaking the task into smaller, manageable steps.* A **gate** between steps checks the intermediate output (pass → continue, fail → stop or fix). Use it when a task decomposes cleanly into fixed stages, e.g., generate a story → improve it → polish it.

### 2. Parallelization
Nodes run in parallel when they do not depend on each other's outputs. Define multiple nodes that operate independently, connect them to a common starting point (e.g., `START`), and merge their outputs into a downstream node. The notebook's example fans out `character`, `setting` and `premise` generation for a story topic, then `combine` writes the story intro. Benefits: speed, scalability, modularity. Use it only for independent tasks.

### 3. Routing
*Routing in LangGraph refers to the ability to conditionally determine which node to execute next based on the current state or the output of a node.* It uses `add_conditional_edges`, a state that stores routing decisions, and a condition function that evaluates state or node output. The notebook routes from `llm_call_router` to one of `llm_call_1..3`.

### 4. Orchestrator-worker
*A central LLM dynamically breaks down tasks, delegates them to worker LLMs, and synthesizes their results.* Use it when you cannot predict the subtasks in advance (e.g., writing a report). The key difference from parallelization: in parallelization the subtasks are fixed; in orchestrator-worker they are **determined by the orchestrator** at runtime.

The notebook uses structured output for planning and the **`Send` API** for dynamic fan-out:

```python
class Section(BaseModel):
    name: str = Field(description="Name for this section of the report")
    description: str = Field(description="Brief overview of the main topics and concepts")

class Sections(BaseModel):
    sections: list[Section]

planner = llm.with_structured_output(Sections)

class State(TypedDict):
    topic: str
    sections: list[Section]
    completed_sections: Annotated[list, operator.add]   # workers write in parallel → reducer required
    final_report: str

def assign_workers(state: State):
    return [Send("llm_call", {"section": s}) for s in state["sections"]]

builder.add_conditional_edges("orchestrator", assign_workers, ["llm_call"])
builder.add_edge("llm_call", "synthesizer")
```

### 5. Evaluator-optimizer
*One LLM call generates a response while another provides evaluation and feedback in a loop.* It works best when there are clear evaluation criteria and iterative refinement adds measurable value, i.e., when LLM responses can be demonstrably improved by feedback and the LLM can provide that feedback. The notebook grades jokes with structured output:

```python
class Feedback(BaseModel):
    grade: Literal["funny", "not funny"]
    feedback: str

evaluator = llm.with_structured_output(Feedback)

def route_joke(state):
    return "Accepted" if state["funny_or_not"] == "funny" else "Rejected + Feedback"
```

**Always add an iteration cap.** Without one, a strict evaluator can loop forever (see scenario S53).

| Pattern | Subtasks known upfront? | Parallel? | Loop? |
|---------|-------------------------|-----------|-------|
| Prompt chaining | Yes (fixed stages) | No | No |
| Parallelization | Yes (fixed branches) | Yes | No |
| Routing | Yes (fixed destinations) | One branch | No |
| Orchestrator-worker | **No** (planned at runtime) | Yes (`Send`) | No |
| Evaluator-optimizer | Yes | No | **Yes** (bounded) |

---

## 2. Claude Code as an Agentic Harness (`claudecode/`, `claude.pdf`)

The `claudecode/` folder shows how a coding agent is configured for a LangChain 1.x project. The building blocks map onto general agent design:

| Building block | In the dump | Purpose |
|----------------|-------------|---------|
| **Project memory file** (`CLAUDE.md`) | Project purpose, environment, common commands, architecture, editing conventions | Always-loaded context so the agent follows repo conventions |
| **Skills** (`.claude/skills/*/SKILL.md`) | `research-topic`, `topic-research`, `opensource-documentation` | Reusable procedures loaded **on demand** (progressive disclosure), each with input, workflow, output format and fallbacks |
| **Subagents** (`.claude/agents/*.md`) | `code-improvement-advisor.md` with scope, methodology, output format, checklist and memory rules | Isolated context window + specialised instructions; keeps the main thread's context clean |
| **Subagent memory** | `.claude/agent-memory/code-improvement-advisor/` | Persistent notes across sessions (e.g., the LiteLLM callback pitfall) |
| **Hooks** (`.claude/settings.json`) | `PostToolUse` runs `posttool.sh` to log tool name + timestamp; `Notification` runs a PowerShell notifier | Deterministic automation around the agent loop (logging, checks) that does not depend on the model remembering |
| **Plugins** (`my-first-plugin/.claude-plugin/plugin.json`) | Name, description, version, author | Package skills, agents, hooks and commands for reuse |
| **Agent teams** | `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` | Multiple agents collaborating, vs subagents that report back to one lead |

### Multi-agent patterns (`blog_multi_agent_systems.md`)

The dump's multi-agent blog names four core patterns: **Supervisor**, **Pipeline**, **Swarm** and **Hierarchical**.

| Pattern | Coordination | Best for | Main risk |
|---------|--------------|----------|-----------|
| Pipeline | Fixed sequence (research → write → review) | Repeatable multi-stage content | Errors propagate downstream |
| Supervisor | Central agent delegates to specialists | Dynamic task routing | Supervisor becomes a bottleneck |
| Swarm | Peers hand off to each other | Open-ended collaboration | Harder to control and trace |
| Hierarchical | Supervisors of supervisors | Large teams | Coordination overhead |

The post also lists the catch: **cost, latency and error propagation** grow with the number of agents.

### PageIndex as agent tools (`7-vectorlessrag.ipynb`)

This notebook wraps PageIndex as two LangChain tools for `create_agent`:
- `get_outline()`: returns the hierarchical outline (table of contents) as JSON.
- `search_doc(query)`: returns content relevant to a query.

The agent calls `get_outline` first, picks a section, calls `search_doc`, then answers. The whole retrieval path is visible in `result["messages"]`, which is the interpretability benefit over embeddings. See [VECTORLESS-CAG-AND-GRAPHRAG.md](../04-agentic-rag/VECTORLESS-CAG-AND-GRAPHRAG.md) for the core PageIndex mechanics.

### Autoresearch loop (`vibe_training_demo.ipynb`)
A deliberately weak training baseline is improved first by one round of human "vibe" feedback, then by an agent that edits the training script, reruns it, and reads the loss curve. This is **evaluator-optimizer applied to code**: propose a change → measure → keep or revert. Lesson: an automated loop is only as good as its metric, and a falling training loss does not prove generalisation.

### Gateway guardrail pitfall (from subagent memory)
The dump's agent memory records that a `GuardrailViolation` raised inside a LiteLLM `input_callback` **did not block** the LLM call, because callbacks are meant for logging/mutation and swallow exceptions. For blocking guardrails, validate **before** calling `completion()` in a wrapper function.

---

## 3. Serving Tools & Chains: MCP + LangGraph and LangServe

### MCP servers as LangGraph tools (`mcplanggraph/`)
One `MultiServerMCPClient` connects to two servers over **different transports**:
- `"math"`: `stdio`, launched as a subprocess (`python mathserver.py`).
- `"weather"`: `streamable_http` at `http://localhost:8000/mcp` (a `FastMCP("Weather")` server).

`tools = await client.get_tools()` converts MCP tools into LangChain tools, which are then bound to a **Groq** model in the legacy prebuilt `create_react_agent(model, tools)`. One agent can therefore use local and remote MCP servers together.

### LangServe (`lcel/`)
`serve.py` exposes an LCEL chain (`prompt | ChatGroq | StrOutputParser`) as a FastAPI app with `add_routes(app, chain, path="/chain")`, which adds `/chain/invoke`, `/chain/stream`, `/chain/batch` and a playground. `client.py` is a Streamlit UI that POSTs `{"input": {"language": ..., "text": ...}}` to `/chain/invoke`. LangServe is now in maintenance mode; for new projects, serve graphs with LangGraph's own API server or a plain FastAPI endpoint that calls `chain.invoke`. The pattern (chain → HTTP endpoint → UI client) still applies.

---

## Next Steps

- [LangSmith evaluation, vector stores & semantic chunking](../04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md)
- Run `python3 scripts/verify_bootcamp_round3.py`
