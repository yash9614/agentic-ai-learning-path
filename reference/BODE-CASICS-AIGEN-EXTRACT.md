# bode_casics_aigen — Best Materials Extract

Source dump: [yash9614/bode_casics_aigen](https://github.com/yash9614/bode_casics_aigen)

Cleaned versions of many of these already live in [genai-learning-lab](https://github.com/yash9614/genai-learning-lab). This file highlights the highest-value agentic and GenAI pieces and points to the original code.

## Highest-Priority for Agentic Path

### 1. LangGraph Crash Course
**Folder:** `langgraph-crash-course-main/`

| Notebook / File | Topic |
|-----------------|-------|
| `1_simple_graph.ipynb` | Basic StateGraph |
| `2_graph_with_condition.ipynb` | Conditional edges |
| `3_chatbot.ipynb` | Chatbot |
| `4_tool_call.ipynb` | Tool calling |
| `5_tool_call_agent.ipynb` | Tool-calling agent |
| `6_memory.ipynb` | Memory |
| `7_langsmith_tracing.ipynb` | LangSmith tracing |
| `8_HITL.py` | Human-in-the-loop |

Maps to stages 02, 03, and 05.

### 2. CrewAI Crash Course
**Folder:** `Gen_AI_CrewAI_Crash_Course/`

| File | Topic |
|------|-------|
| `1_email_agent.ipynb` | Simple email agent |
| `2_email_agent_with_tool.ipynb` | Email agent + tool |
| `3_crew.ipynb` | Crew basics |
| `4_crew_with_tools.ipynb` | Crew with tools |
| `5_yaml.py` | YAML config |
| `6_memory.py` | Memory |
| `marketing-crew/` | Marketing crew example |

Maps to multi-agent patterns (stage 06) and genai-learning-lab stage 5.

### 3. MCP Exercise
**Folder:** `MCP_wala_excercise/`

- `mcp_server.py` — MCP server
- `01_mcp_client.py` — MCP client
- `data/` and `solution/`

Maps to stage 07 (MCP integration).

### 4. Travel Assistant Assignment
**Folder:** `Assignment_Travel_Assistant/`

Practical agent assignment (app.py + notebook + solution). Good project reference for a tool-using assistant.

## Strong GenAI / RAG Foundations

| Folder | Focus |
|--------|-------|
| `GenAI_LLM_Call_Resources` | Basic LLM calls |
| `GenAI_Key_Parameters_Resources` | Temperature, etc. |
| `GenAI_PromptTemplate_Chain_Resources` | Prompt templates and chains |
| `GenAI_ChromaDB_Intro_Resources` | Chroma + embeddings |
| `GenAI_Metadata_Filtering_Resources` | Metadata filtering |
| `GenAI_Queries_Resources` | Query patterns |
| `GenAI_Exercise5` / `GenAI_Exercise6` | Real Estate RAG and E-commerce style projects |
| `GenAI_Leave_Management_APP` | Leave management (MCP-related) |
| `GenAI_Finance_App_Resources` | Finance data extractor |
| `GenAI_Project1_resources` / `Project2` / `Project3` | Project resources |
| `course-gen-ai-main` | Structured agent course materials |
| `agentcore-crash-course-main` | AgentCore patterns |

## How to Use

1. For LangGraph basics and HITL → start with `langgraph-crash-course-main/`.
2. For multi-agent → `Gen_AI_CrewAI_Crash_Course/`.
3. For MCP → `MCP_wala_excercise/`.
4. For hands-on projects → use the cleaned versions in [genai-learning-lab](https://github.com/yash9614/genai-learning-lab) (Real Estate, E-commerce, Leave Management, CrewAI, Finance).
5. Cross-reference the agentic stages in this repo.

## Mapping to Learning Path

| Learning Path | bode_casics Material |
|---------------|----------------------|
| 02 LangGraph | langgraph-crash-course 1–6 |
| 03 ReAct & Tools | tool_call + tool_call_agent notebooks |
| 05 HITL | 8_HITL.py |
| 06 Workflows / Multi-agent | CrewAI crash course |
| 07 MCP | MCP_wala_excercise |
| Projects | Travel Assistant + GenAI projects |

Related: [genai-learning-lab ROADMAP](https://github.com/yash9614/genai-learning-lab/blob/main/ROADMAP.md)
