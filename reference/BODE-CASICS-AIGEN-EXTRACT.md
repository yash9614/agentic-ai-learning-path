# bode_casics_aigen — Best Materials Extract

Source dump: [yash9614/bode_casics_aigen](https://github.com/yash9614/bode_casics_aigen)

Cleaned versions of many of these already live in [genai-learning-lab](https://github.com/yash9614/genai-learning-lab). This file highlights the highest-value agentic and GenAI pieces, tech stacks, and must-do projects.

## Must-Do Projects (Highlighted)

| Priority | Project | Tech Stack | Why Must-Do |
|----------|---------|------------|-------------|
| **1** | E-commerce Chatbot (Project 2) | Streamlit + Llama 3.3 via Groq + semantic router (FAQ vs SQL) + real-time DB | Classic production pattern: intent routing + structured queries |
| **2** | HR Assist / Leave Management (Project 3 + Leave App) | MCP server + Claude Desktop client + uv + email tools | Direct MCP experience with real tools |
| **3** | CrewAI Marketing / Email Crew | CrewAI + tools + YAML config + memory | Multi-agent collaboration pattern |
| **4** | LangGraph Crash Course sequence | LangGraph (graphs, tools, memory, HITL) + LangSmith | Core agent fundamentals |
| **5** | Travel Assistant Assignment | Agent + tools (assignment structure) | Practical tool-using assistant |

## Project Deep Dive

### E-commerce Chatbot (GenAI_Project2_resources)
- **Goal:** Intelligent chatbot that routes between FAQ (RAG-style) and SQL product queries.
- **Intents:** `faq` (platform questions) and `sql` (e.g. "Nike shoes under Rs. 3000").
- **Tech:** Streamlit UI, Llama 3.3 via Groq, semantic routing, real-time database access.
- **Run:** `streamlit run app/main.py` (after setting GROQ keys in `.env`).
- **Value:** Router + structured data access is a high-frequency interview pattern.

### HR Assist MCP Server (GenAI_Project3_Resources + GenAI_Leave_Management_APP)
- **Goal:** Agentic system that automates HR workflows (onboarding / leave) via MCP tools.
- **Tech:** Python MCP server (`server.py`), Claude Desktop as client, uv, email tools (`emails.py`).
- **Value:** Real MCP server + client pattern with practical tools.

### CrewAI Crash Course (Gen_AI_CrewAI_Crash_Course)
- **Goal:** Role-based multi-agent collaboration.
- **Tech:** CrewAI, tools, YAML config, memory, marketing-crew example.
- **Notebooks:** email agent → email + tool → crew → crew with tools → YAML → memory.
- **Value:** Clear multi-agent alternative to LangGraph supervisor.

### LangGraph Crash Course (langgraph-crash-course-main)
- **Tech:** LangGraph + LangSmith.
- **Sequence:** simple graph → conditional → chatbot → tool call → tool agent → memory → tracing → HITL (`8_HITL.py`).
- **Value:** Fastest path to working LangGraph agents with HITL.

### MCP Exercise (MCP_wala_excercise)
- **Tech:** MCP server + client scripts.
- **Value:** Minimal MCP example before the larger HR server.

### Travel Assistant (Assignment_Travel_Assistant)
- **Tech:** Agent assignment structure (app.py + notebook + solution).
- **Value:** Practical tool-using assistant project.

## Strong GenAI / RAG Foundations

| Folder | Focus | Tech |
|--------|-------|------|
| `GenAI_LLM_Call_Resources` | Basic LLM calls | Groq / OpenAI-compatible |
| `GenAI_Key_Parameters_Resources` | Temperature, etc. | LLM params |
| `GenAI_PromptTemplate_Chain_Resources` | Prompt templates and chains | LangChain |
| `GenAI_ChromaDB_Intro_Resources` | Chroma + embeddings | ChromaDB |
| `GenAI_Metadata_Filtering_Resources` | Metadata filtering | Chroma |
| `GenAI_Exercise5` / `Exercise6` | Real Estate RAG style | Streamlit + RAG |
| `GenAI_Finance_App_Resources` | Finance data extractor | GenAI pipeline |
| `course-gen-ai-main` | Structured agent course | Agents |
| `agentcore-crash-course-main` | AgentCore patterns | AWS AgentCore |

## How to Use

1. **Must-do first:** E-commerce chatbot (router + SQL) and HR MCP server.
2. Then CrewAI marketing/email crew.
3. Parallel: work through LangGraph crash course (especially tool agent + HITL).
4. Use cleaned versions in [genai-learning-lab](https://github.com/yash9614/genai-learning-lab) for structured READMEs; refer to the dump for original code.
5. Cross-reference stages in this repo.

## Mapping to Learning Path

| Learning Path | bode_casics Material |
|---------------|----------------------|
| 02 LangGraph | langgraph-crash-course 1–6 |
| 03 ReAct & Tools | tool_call + tool_call_agent notebooks |
| 05 HITL | 8_HITL.py |
| 06 Workflows / Multi-agent | CrewAI crash course |
| 07 MCP | MCP_wala_excercise + HR Assist MCP server |
| Projects | E-commerce chatbot, Leave/HR MCP, Travel Assistant |

Related: [genai-learning-lab ROADMAP](https://github.com/yash9614/genai-learning-lab/blob/main/ROADMAP.md)
