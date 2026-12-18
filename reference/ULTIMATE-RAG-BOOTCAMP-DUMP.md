# Ultimate RAG Bootcamp Dump — Mapping

Source: [yash9614/Ultimate-gar-Bootcamp-Using-angchain-angGraph-Lngsmith](https://github.com/yash9614/Ultimate-gar-Bootcamp-Using-angchain-angGraph-Lngsmith)

Raw course dump. Use this file to find the highest-value notebooks and PDFs. Prefer the cleaned [Ultimate-RAG-Bootcamp](https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith) when available.

## Highest-Priority Notebooks

| Topic | Notebooks |
|-------|-----------|
| Agentic / Corrective / Adaptive RAG | `1-AgenticRAG.ipynb`, `1-agenticrag.ipynb`, `2-CorrectiveRAG.ipynb`, `4-AdaptiveRAG.ipynb`, `3-COTRag.ipynb` |
| Query techniques | `1-queryexpansion.ipynb`, `2-querydecomposition.ipynb`, `3-HyDE.ipynb`, `5-QueryPlanningdecomposition.ipynb` |
| Retrieval | `1-densesparse.ipynb`, `2-reranking.ipynb`, `3-mmr.ipynb`, `6-Iterativeretrieval.ipynb` |
| Chunking & embeddings | `1-semantichunking.ipynb`, embedding notebooks |
| Evaluation | `1-rag_evaluation.ipynb` |
| Agents & multi-agent | `2-ReAct.ipynb`, `7-ReActAgents.ipynb`, `8-multiagent.ipynb` |
| LangGraph basics | `1-simplegraph.ipynb`, `5-ChainsLangGraph.ipynb`, state schema notebooks |
| Vector stores | `1-chromadb.ipynb`, `2-faiss.ipynb`, Pinecone notebooks |
| Data ingestion | `0-DataIngestParsing/` (PDF, DOC, CSV, Excel, JSON, database parsing) |
| Graph / advanced | `graphdb/` (`experiments.ipynb`, `promptstatergies.ipynb`), `Final+Graphdb.pdf` |
| End-to-end | `endtoendproject/` (main.py, streamlit_app.py, uv) |

## Key PDFs (Concepts)

- `1-+AI+agents+vs+agentic+AI.pdf`
- `18-Agents.pdf`
- `37-Dense+And+Sparse+Retrieval.pdf`
- `37.1-Corrective+RAGs.pdf`
- `40-Reranking.pdf`
- `42.1-MMR.pdf`
- `45-Query+Expansion+Technique.pdf`
- `47-Query+Decomposition.pdf`
- `48-HyDE+Technique.pdf`
- `78-83-Autonomousrag.pdf`
- `83-86-Multiagent+RAG.pdf`
- `89-90+CAG.pdf` (Corrective / Adaptive related)
- `91-95+RAG+Evaluation.pdf`
- `33-Semantic+Chunking.pdf`
- `49-Multimodal.pdf`

## Folder Details

### 0-DataIngestParsing
Notebooks for loading and parsing multiple formats (PDF, DOC, CSV/Excel, JSON, database) plus architecture diagrams. Useful before building any RAG pipeline.

### endtoendproject
Full Streamlit + Python project structure (main.py, streamlit_app.py, pyproject.toml, uv.lock). Good reference for packaging a RAG app.

### graphdb
Experiments and prompt strategies notebooks plus Final+Graphdb.pdf. Complements GraphRAG concepts.

## How to Use with the Learning Path

| Learning Path Stage | Dump Material |
|---------------------|---------------|
| 01 Foundations | Agents vs Agentic AI PDF |
| 02 LangGraph | simplegraph, ChainsLangGraph, state schema notebooks |
| 03 ReAct & Tools | ReAct, ReActAgents notebooks |
| 04 Agentic RAG | AgenticRAG, CorrectiveRAG, AdaptiveRAG, HyDE, dense+sparse, reranking, evaluation, semantic chunking |
| 06 Workflows | multiagent, multi-agent RAG PDF |
| 08 Projects | endtoendproject folder |

## Recommended Practice Order

1. Data ingestion notebooks (0-DataIngestParsing) — understand loaders
2. Simple graph + ReAct agent
3. Agentic RAG + Corrective RAG
4. Hybrid (dense + sparse) + reranking + MMR
5. HyDE / query expansion / decomposition
6. Evaluation notebook (Hit@K + generation metrics)
7. Multi-agent RAG or endtoendproject (Streamlit)
8. Optional: graphdb experiments + Final+Graphdb.pdf

Cross-reference: [PRODUCTION-RAG-PIPELINE.md](PRODUCTION-RAG-PIPELINE.md), [RAGAS-METRICS.md](RAGAS-METRICS.md), [EXTERNAL-RAG-RESOURCES.md](EXTERNAL-RAG-RESOURCES.md).

---

## Synthesized Deep-Dive Guides (from Both Bootcamp Dumps)

Both `Ultimate-gar-Bootcamp-Using-angchain-angGraph-Lngsmith` and `D-Downloads-sagenic-ri-btcamp-with-alngjraph-and-raghen` have been audited (skipping duplicate `(1)` copies and already-covered introductory notebooks):

| Unexplored Dump Materials | Synthesized Guide in This Repo |
|---------------------------|--------------------------------|
| `PageIndex_Vectorless_RAG_CrashCourse`, `Vectorless_vs_Traditional_RAG.pptx`, `cache_augment_generation.ipynb`, `89-90+CAG.pdf`, `graphdb/`, `Final+Graphdb.pdf` | [Vectorless RAG (PageIndex), CAG & GraphRAG](../04-agentic-rag/VECTORLESS-CAG-AND-GRAPHRAG.md) |
| `3-COTRag.ipynb`, `4-Selfreflection.ipynb`, `5-QueryPlanningdecomposition.ipynb`, `6-Iterativeretrieval.ipynb`, `7-answersynthesis.ipynb`, `8-multiagent.ipynb`, `ragmemory.ipynb`, `1-multimodalopenai.ipynb`, `0-DataIngestParsing/` | [Autonomous & Multimodal RAG](../04-agentic-rag/AUTONOMOUS-AND-MULTIMODAL-RAG.md) |
| `langchain_guardrails_crash_course.ipynb`, `llm_gateway_tutorial.ipynb`, `3-Debugging/`, `bloggeneration/`, `ainewsagentic/`, `endtoendproject/` | [Guardrails, LLM Gateway & Bootcamp Apps](../06-workflows-and-routing/GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md) |
| Interview Q&As Q77–Q90, Scenarios S44–S49, Paradigm Selector Matrix & Offline Verification Script | [Debugging Scenarios — Part F](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-f--bootcamp-advanced-rag-guardrails--llm-gateway-questions) · [Diagrams & Decision Matrices](../08-projects-and-interview/DIAGRAMS-AND-DECISION-MATRICES.md#advanced-rag-paradigm--llm-gateway-matrices-from-bootcamp-dumps) · [`scripts/verify_advanced_rag_patterns.py`](../scripts/verify_advanced_rag_patterns.py) |

---

## Round 3 — More Bootcamp Dump Materials

| Dump Materials | Synthesized Guide in This Repo |
|----------------|--------------------------------|
| `1-rag_evaluation.ipynb`, `91-95+RAG+Evaluation.pdf`, `1-chromadb.ipynb`, `2-faiss.ipynb`, `3-Othervectorstores.ipynb`, `PineconeVectorDB.ipynb`, `Datastaxdb+(1).ipynb`, `23-+Vector+store+vs+Vector+Databases.pdf`, `1-semantichunking.ipynb`, `33-Semantic+Chunking.pdf` | [LangSmith Evaluation, Vector Stores & Semantic Chunking](../04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md) |
| `1-Humanintheloop.ipynb`, `1-streaming.ipynb` | [HITL State, Time Travel & Streaming](../05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md) |
| `4- Workflows/` (5 notebooks), `24-28+Workflows.pdf`, `13.1-Router+.pdf`, `claudecode/`, `claude.pdf`, `mcplanggraph/`, `lcel/` | [Workflow Patterns, Claude Code Agents & Tool Serving](../06-workflows-and-routing/WORKFLOW-PATTERNS-CLAUDE-CODE-AND-TOOL-SERVING.md) |
| Interview Q&As Q91–Q112, scenarios S50–S57, round 3 matrices, offline script | [Debugging Scenarios — Part G](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-g--bootcamp-evaluation-hitl-state-workflows-vector-stores--agent-harness-questions) · [`scripts/verify_bootcamp_round3.py`](../scripts/verify_bootcamp_round3.py) |

Note: `89-90+CAG.pdf` covers Cache-Augmented Generation (see the Vectorless/CAG/GraphRAG guide), not Corrective/Adaptive RAG.

Skipped as duplicates: all `(1)` copies, and repeated copies of `langchain_updated`/`lanchainupdated`/`claudecode/updatedlangchain` notebooks 1–6 and `1.1openai/` (already covered by the LangChain guides).

---

## Round 4 — Remaining Bootcamp Dump Materials

| Dump Materials | Synthesized Guide in This Repo |
|----------------|--------------------------------|
| `1-queryexpansion.ipynb`, `2-querydecomposition.ipynb`, `3-HyDE.ipynb`, `1-densesparse.ipynb`, `2-reranking.ipynb`, `3-mmr.ipynb`, `45-Query+Expansion+Technique.pdf`, `47-Query+Decomposition.pdf`, `48-HyDE+Technique.pdf`, `37-Dense+And+Sparse+Retrieval.pdf`, `40-Reranking.pdf`, `42.1-MMR.pdf`, `endtoendproject/src/` | [Query Transforms & Retrieval Strategies](../04-agentic-rag/QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md) |
| `2-CorrectiveRAG.ipynb`, `4-AdaptiveRAG.ipynb`, `1-agenticrag.ipynb`, `1-AgenticRAG (1).ipynb`, `35-39-RAGS.pdf`, `37.1-Corrective RAGs.pdf` | [Corrective, Adaptive & Agentic RAG Graphs](../04-agentic-rag/CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md) |
| `1-chatbots.ipynb`, `ragmemory.ipynb`, `3-DataclassStateSchema.ipynb`, `4-pydantic.ipynb`, `ainewsagentic/src/` | [Conversation Memory & State Schemas](../02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md) |
| `5-Promptvsfinetunignvsrag.pdf`, `1-2RAG.pdf`, `6-7Corecomponents+OF+RAG.pdf`, `1-+AI+agents+vs+agentic+AI.pdf` | [Customizing LLMs, RAG Phases & Agents vs Agentic AI](../01-foundations-agents/CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md) |
| Interview Q&As Q113–Q138, scenarios S58–S67, round 4 matrices, offline script | [Debugging Scenarios — Part H](../08-projects-and-interview/DEBUGGING-SCENARIOS.md#part-h--bootcamp-query-transforms-retrieval-strategies-correctiveadaptive-rag-memory--state-schemas) |

The cleaned [Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith](https://github.com/yash9614/Ultimate-RAG-Bootcamp-LangChain-LangGraph-LangSmith) reorganizes the same dump into modules `01-foundations` … `10-projects` plus `reference/`; no distinct new notebooks were found there beyond small helpers such as `04-retrieval/hybrid_rrf.py`.
