# Customizing LLMs, the RAG Architecture Phases & Agents vs Agentic AI

> Synthesized from the bootcamp slide decks `5-Promptvsfinetunignvsrag.pdf`, `1-2RAG.pdf`, `6-7Corecomponents+OF+RAG.pdf` and `1-+AI+agents+vs+agentic+AI.pdf`. These are handwritten concept slides that earlier rounds listed but did not turn into notes. Concepts are summarized in original wording.

---

## 1. Prompt Engineering vs Fine-Tuning vs RAG

The slides present three ways to customize a base LLM ("[AI Assistant]"):

```mermaid
flowchart TB
    subgraph PE["1) Prompt Engineering"]
        A1["Ask as a chef /<br/>provide instructions or a recipe"] --> B1["Base LLM"] --> C1["Customized output"]
    end
    subgraph FT["2) Fine-Tuning"]
        A2["Base LLM"] --> B2["Train with training data<br/>(+ human feedback)"] --> C2["Fine-tuned LLM"]
    end
    subgraph RG["3) RAG"]
        A3["Knowledge base"] --> B3["Vector DB"]
        Q3["User query"] --> B3
        B3 --> C3["Retrieved docs +<br/>augmented prompt"] --> D3["Base LLM"] --> E3["Answer"]
    end
```

| | Prompt engineering | Fine-tuning | RAG |
|--|--------------------|-------------|-----|
| **Specific instructions** | Proper domain-specific training data | | Store documents in a vector DB |
| **Structured prompts** | Train the model on the data | | Retrieve relevant docs for each query |
| **Model remains unchanged** | Create a specialized version | | LLM generates the answer from context |
| **Pros** | No retraining; instant results; no training cost; works with any LLM | Deeply specialized knowledge; consistent behaviour; no prompt engineering; better for specific domains | Always up to date; no retraining; cost-effective; accuracy is high; can provide citations |
| **Cons** | Limited by model knowledge; inconsistent results; no training cost but still limited context; works within what the LLM already knows | Expensive; requires ML expertise; runs the risk of being overfit for specific domains | Infrastructure setup; retrieval quality affects results; context window limitations |
| **Best for** | Generic, simple tasks | High-volume use; when accuracy is critical | Generic purpose tasks; quick prototyping |

(The slide lists some points loosely; the table groups them by the column they belong to.)

**How to choose:**
- Need **new knowledge** that changes often → RAG.
- Need a **new style, format or behaviour** → fine-tuning (or prompting first).
- Need a quick result with general knowledge → prompt engineering.
- They combine: a fine-tuned model can still use RAG, and RAG prompts are themselves prompt engineering.

---

## 2. What RAG Is and Why (from `1-2RAG.pdf`)

*RAG (Retrieval-Augmented Generation) is a powerful technique that enhances AI language models by combining their generation capabilities with external knowledge retrieval.*

The slides explain it with:
- **Open-book vs closed-book exam:** a closed-book model answers only from what it memorized during training; an open-book (RAG) model can look up reference material for more accurate, detailed and up-to-date answers.
- **Problem with a plain LLM:** for *"What is the current share price of XYZ?"* or *"What is LangGraph?"*, the base model may hallucinate, say *"I don't know"*, or *"give a recipe book, create something amazing"*. With RAG it retrieves from a **vector database** built from text, PDF and image data, then answers.
- **Augmentation formula:**

$$\text{Augmented} = \{\text{text "Recent research increased by 10\%"},\ \text{"Source: Tesla Annual Report 2023"},\ \text{"date"}\} \;+\; \text{prompt}$$

- **Customer-support example:** *"What's your return policy for items bought during the Black Friday sale?"* — the LLM plus customer support documents returns the policy (*30-day return window*).

### Business impact examples
| Industry | With RAG |
|----------|----------|
| **Cost savings** | JPMorgan saved \$150M annually by implementing RAG for research analysis instead of fine-tuning models monthly |
| **Accuracy** | Microsoft reported a 94% reduction in AI hallucination after implementing RAG in their Copilot products |
| **Flexibility** | Bloomberg updates their financial AI assistant hourly with new market data, which is impossible with traditional LLMs |
| **Compliance** | Healthcare companies use RAG to ensure AI responses always cite approved medical sources |

(Treat these figures as the course's illustrative claims, not independently verified numbers.)

---

## 3. Core Components of RAG: Three Phases (`6-7Corecomponents+OF+RAG.pdf`)

The architecture diagram is split into three phases: **1. Document Ingestion Phase**, **2. Query Processing Phase**, **3. Generation Phase**.

```mermaid
flowchart LR
    subgraph I["1. Document Ingestion"]
        D["PDF / DOC / website"] --> SP["Text splitter<br/>(chunk1, chunk2, chunk3)"]
        SP --> EM["Embedding model<br/>[0.1, 0.5, 0.9]"]
        EM --> V[("Vector DB<br/>FAISS, ChromaDB, DataStax, Pinecone")]
    end
    subgraph Q["2. Query Processing"]
        U["User input / query"] --> QE["Embedding model"] --> QS["Search the document text"]
        V --> QS
        QS --> RR["Retrieved chunks D1, D2, D3"]
        RR --> RK["Rerank? (optional)<br/>learn similarity / evaluation distance"]
        RK --> AUG["Original query + retrieved context<br/>→ augmented prompt"]
    end
    subgraph G["3. Generation"]
        AUG --> LLM["LLM (OpenAI, Groq, Google Gemini)"] --> OUT["Summarized output / answer"]
    end
```

Key points from the slides:
- **Embeddings** turn chunks into vectors such as `[0.1, 0.5, 0.9]`; the same embedding model must embed documents and queries.
- **Vector DB** options shown: FAISS, ChromaDB, DataStax (AstraDB), Pinecone. Similarity search returns the top chunks.
- **Reranking is optional:** learn a better similarity / evaluation distance between query and chunks before building the augmented prompt.
- **LLM choices for generation:** OpenAI, Groq, Google Gemini.

---

## 4. AI Agents vs Agentic AI (`1-+AI+agents+vs+agentic+AI.pdf`)

| | AI agents | Agentic AI |
|--|-----------|------------|
| **Definition** | Software programs designed to perform specific tasks with a degree of autonomy (without human intervention) | Systems where multiple AI agents **collaborate** and make decisions independently to achieve a larger goal, emphasizing adaptability and learning from experience rather than just following predefined rules |
| **Functionality** | Handle specific tasks; limited autonomy | Focus on the overall system; learn; adapt; make complex decisions |
| **Decision making** | Predefined rules | Autonomous decisions based on real-time data and circumstances |
| **Scope** | Single entity with a specific purpose | Network of agents working together to achieve a goal |

**Examples from the slides:**
- *AI agent — customer service chatbot:* answers users' questions, or a chatbot with a retriever over a vector DB (RAG chatbot).
- *AI agent — automated banking bot:* processes routine, predefined transactions.
- *Agentic AI — smart home system:* thermostat ↔ appliances, with security. The loop is **Perception** (gather data from surroundings) → **Reasoning** (understand what is going on) → **Action** (take a specific action) → **Learning** (improve and adapt over time), with **reduce electricity** as the goal.
- *Agentic AI — personalized health assistant:* analyses a patient's medical history, real-time health data and lifestyle factors to provide personalized care recommendations, adapting through medical research and patient feedback.

The slides also place the **LLM model** as the **brain of the AI agent**, with tools and databases attached.

> In practice the terms overlap: many "agentic" systems use a single LLM-driven agent with tools and loops. The useful distinction for design is **fixed rules / single task** versus **goal-driven planning, adaptation and collaboration**.

---

## Next Steps

- [LangChain Core Building Blocks](LANGCHAIN-CORE-BUILDING-BLOCKS.md)
- [RAG Fundamentals](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md)
- Run `python3 scripts/verify_bootcamp_round4.py`
