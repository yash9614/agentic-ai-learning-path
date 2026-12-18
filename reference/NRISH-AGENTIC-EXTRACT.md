# Nrish_Karik_SataDience — Agentic AI Materials Extract

Source: [yash9614/Nrish_Karik_SataDience](https://github.com/yash9614/Nrish_Karik_SataDience) — folders `full-stack-ai-with-python/` and `generative-ai-mastery/Materials/`.

This file maps the **agent-related** parts of those references to guides in this repo. Secrets found in the reference code (API keys, a Neo4j password) are not copied; use `.env`.

## Mapping

| Reference material | Agentic concept | Guide in this repo |
|--------------------|-----------------|--------------------|
| `full-stack-ai-with-python/prompts/cot.py` | Step-by-step chain-of-thought in JSON | [From-Scratch Tool Agent](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md#1-from-chain-of-thought-to-an-agent) |
| `full-stack-ai-with-python/weather_agent/` | CoT tool agent loop, Pydantic steps, tool registry, `run_command` risk | [From-Scratch Tool Agent](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md) |
| `generative-ai-mastery/Materials/OpenAI/Openai-demo/openaidemo2.ipynb` | Function calling, legacy `functions` vs `tools`, `eval` risk | [From-Scratch Tool Agent §4](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md#4-prompted-loop-vs-native-tool-calling-vs-langgraph) |
| `generative-ai-mastery/Materials/LangChain_Complete_Notebook.ipynb` | LangChain ReAct agent with tools, memory types | [From-Scratch Tool Agent §5](../03-react-and-tool-calling/FROM-SCRATCH-TOOL-AGENT.md#5-langchain-agents-reference-notebook-view) · [Memory strategies](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#2-short-term-memory-strategies-langchain-notebook) |
| `full-stack-ai-with-python/langraph_learn/chat.py` | `add_messages` reducer, nodes return updates | [State, Routing & Checkpointing §1](../02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md#1-message-state-with-the-add_messages-reducer-chatpy) |
| `full-stack-ai-with-python/langraph_learn/chat_2.py` | Conditional edges, evaluation/fallback routing | [§2](../02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md#2-conditional-edges-for-evaluation--fallback-chat_2py) |
| `full-stack-ai-with-python/langraph_learn/chat_checkpoint.py` | MongoDB checkpointer, `thread_id`, streaming values | [§3](../02-langgraph-basics/STATE-ROUTING-CHECKPOINTING.md#3-checkpointing-with-mongodb-and-thread_id-chat_checkpointpy) |
| `full-stack-ai-with-python/rag/` | Qdrant retrieval with page metadata (retrieval as a tool) | [Retrieval Tools & Queued RAG §1](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md#1-the-base-rag-service-ragchatpy) |
| `full-stack-ai-with-python/rag_queue/` | FastAPI + RQ + Redis/Valkey queued processing, worker and status bugs | [§2](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md#2-queued-rag-with-fastapi--rq-rag_queue) |
| `generative-ai-mastery/Materials` vector store demos, LlamaIndex notebooks | Retrieval sources, query vs chat engine | [§3](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md#3-multi-source-knowledge-agents) |
| `generative-ai-mastery/Materials/Multi_dataframe_Agents.ipynb` | DataFrame agents, `allow_dangerous_code=True` | [§4](../04-agentic-rag/RETRIEVAL-TOOLS-AND-QUEUED-RAG.md#4-data-questions-dataframe-agents-vs-text-to-sql) |
| `full-stack-ai-with-python/mem_agent/mem.py` | mem0 long-term memory with Qdrant (+ optional Neo4j), per-user isolation | [Memory, Voice & Session State §1](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#1-long-term-memory-with-mem0-mem_agentmempy) |
| `full-stack-ai-with-python/voice_agent/` | STT → agent/tools → TTS | [§4](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#4-voice-agents-voice_agent) |
| `full-stack-ai-with-python/ollama_fastapi/server.py` | Local model backend behind FastAPI | [§5](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#5-local-model-backend-ollama_fastapiserverpy) |
| Chainlit and Telegram apps in `generative-ai-mastery/Materials` | Per-session / per-chat state isolation | [§3](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md#3-session-and-state-isolation-in-agent-apps) |
| All of the above | Interview answers, debugging scenarios, diagrams, decision matrices | [Debugging & Interview Questions](../08-projects-and-interview/DEBUGGING-SCENARIOS.md) · [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md) |

## Reference issues worth remembering

- `run_command` executes arbitrary shell commands via `os.system`.
- Function-calling demo parses arguments with `eval`.
- RQ worker job is `async def`; `/job-status` does not handle missing jobs or report status.
- Evaluator router is hardcoded (`if False`).
- Memory agent hardcodes one `user_id`; Neo4j password hardcoded.
- DataFrame agents execute generated code.
