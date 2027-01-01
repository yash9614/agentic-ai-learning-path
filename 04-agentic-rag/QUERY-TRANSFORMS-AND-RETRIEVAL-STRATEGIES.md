# Query Transforms and Retrieval Strategies from the Bootcamp Notebooks

> Synthesized from bootcamp dump notebooks that earlier rounds only listed: `1-queryexpansion.ipynb`, `2-querydecomposition.ipynb`, `3-HyDE.ipynb`, `1-densesparse.ipynb`, `2-reranking.ipynb`, `3-mmr.ipynb`, plus the matching slides (`45-Query+Expansion+Technique.pdf`, `47-Query+Decomposition.pdf`, `48-HyDE+Technique.pdf`, `37-Dense+And+Sparse+Retrieval.pdf`, `40-Reranking.pdf`, `42.1-MMR.pdf`). These notebooks already lean on free components: `HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")` and Groq (`init_chat_model("groq:gemma2-9b-it")`).

---

## 1. Where Each Technique Acts

```mermaid
flowchart LR
    Q["User question"] --> QT{"Query transform?"}
    QT -- "Query expansion" --> QE["Expanded / richer query"]
    QT -- "Decomposition" --> QD["2-4 sub-questions"]
    QT -- "HyDE" --> QH["Hypothetical answer<br/>used as the search text"]
    QT -- "None" --> Q
    QE & QD & QH --> RET["First-stage retrieval"]
    Q --> RET
    RET --> HY["Hybrid: dense FAISS + BM25<br/>(EnsembleRetriever)"]
    RET --> MMR["MMR (diversity)"]
    HY --> RR["Second stage: rerank<br/>(LLM listwise or cross-encoder)"]
    MMR --> RR
    RR --> GEN["Stuff documents → LLM answer"]
```

| Technique | Changes | Extra LLM calls | Helps when |
|-----------|---------|-----------------|-----------|
| Query expansion | The query text before retrieval | 1 | Short or vague queries ("CrewAI agents?") |
| Query decomposition | Splits into sub-questions, retrieves and answers each | 1 + 1 per sub-question | Multi-part / comparison questions |
| HyDE | Replaces the query with a generated hypothetical answer | 1 | Query wording differs a lot from document wording |
| Hybrid (dense + BM25) | Combines two retrievers | 0 | Mix of paraphrases and exact terms |
| MMR | Picks diverse results | 0 | Top-k is full of near-duplicates |
| Reranking | Reorders first-stage candidates | 1 (LLM) or 0 (local cross-encoder) | Precision of the final top-k matters |

---

## 2. Query Expansion (`1-queryexpansion.ipynb`)

The notebook builds: `TextLoader` → `RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)` → FAISS with `all-MiniLM-L6-v2` → **MMR retriever** (`k=5`).

```python
query_expansion_prompt = PromptTemplate.from_template("""
You are a helpful assistant. Expand the following query to improve document retrieval.
Original query: "{query}"
Expanded query:
""")
query_expansion_chain = query_expansion_prompt | llm | StrOutputParser()

rag_pipeline = (
    RunnableMap({
        "input": lambda x: x["input"],
        "context": lambda x: retriever.invoke(
            query_expansion_chain.invoke({"query": x["input"]})
        ),
    })
    | document_chain
)
```

Note that the **original** question is still passed to the answer prompt as `input`; only retrieval uses the expanded query. Keep it that way, otherwise the answer can drift toward the expansion.

**Pitfall:** expansion can add terms the user never meant (query drift). Keep expansions short, and compare against the unexpanded baseline on your evaluation set (see [LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md](LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md)).

---

## 3. Query Decomposition (`2-querydecomposition.ipynb`)

*Query decomposition is the process of taking a complex, multi-part question and breaking it into simpler, atomic sub-questions that can each be retrieved and answered individually.*

The notebook uses Groq (`groq:gemma2-9b-it`) and an MMR retriever (`k=4`):

1. Decompose: `"Decompose the following complex question into 2 to 4 smaller ... sub-questions"`.
2. Parse the returned list (strip bullets and numbering).
3. For each sub-question: retrieve → answer with `create_stuff_documents_chain` (legacy; the LCEL equivalent is `prompt | llm | StrOutputParser()` over the formatted documents).
4. Return each `Q: ... / A: ...` pair.

```python
def decomposition_rag(user_query):
    sub_qs_text = decomposition_chain.invoke({"question": user_query})
    sub_questions = [q.strip("-•1234567890. ").strip() for q in sub_qs_text.split("\n") if q.strip()]
    results = []
    for subq in sub_questions:
        docs = retriever.invoke(subq)
        answer = qa_chain.invoke({"input": subq, "context": docs})
        results.append(f"Q: {subq}\nA: {answer}")
    return "\n\n".join(results)
```

Two strategies:
- **Answer each sub-question independently** (what the notebook does): simple, good for comparisons.
- **Sequential decomposition:** answer sub-question 1, then use that answer to form sub-question 2. Needed for multi-hop questions where later steps depend on earlier answers.

**Pitfalls:** parsing free-text lists is brittle (ask for structured output, e.g., `SubQuestions(items: list[str])`); the notebook returns separate answers rather than one merged answer, so add a final synthesis step if users expect a single response.

---

## 4. HyDE — Hypothetical Document Embeddings (`3-HyDE.ipynb`)

*Instead of embedding the user's query directly, you first generate a hypothetical answer (document) to the query using an LLM, and embed that.* A hypothetical answer looks more like the stored passages than a short question does.

The notebook shows two implementations:

1. **Manual:** `get_hyde_doc(query)` asks the LLM (Groq) for a detailed hypothetical explanation, then `base_retriever.invoke(hypothetical_doc)` searches Chroma with it.
2. **`HypotheticalDocumentEmbedder`** from `langchain.chains.hyde.base` (legacy; in LangChain 1.x it lives in `langchain-classic`, or write the same two steps in LCEL as in option 1):
   - `from_llm(llm=llm, base_embeddings=base_embeddings, prompt_key="web_search")`
   - Built-in prompt keys listed in the notebook: `web_search`, `sci_fact`, `arguana`, `trec_covid`, `fiqa`, `dbpedia_entity`, `trec_news`, `mr_tydi`.
   - Or pass `custom_prompt=PromptTemplate.from_template("Generate a concise hypothetical answer for this topic: {query}")`.

HyDE generates one or more hypothetical documents and averages their embeddings; the averaged vector is then used for nearest-neighbour search.

**Pitfall from the notebook:** it passes `embedding=hyde_embedding_function` to `Chroma.from_documents`. If the HyDE embedder generates hypothetical documents when embedding stored chunks, indexing becomes slow and inconsistent. Index documents with the plain base embeddings, and use HyDE only for queries.

**Other pitfalls:** the hypothetical answer can hallucinate and pull retrieval toward the wrong topic; HyDE adds one LLM call per query. Use it when plain retrieval misses, not by default.

---

## 5. Hybrid Retrieval with `EnsembleRetriever` (`1-densesparse.ipynb`)

```python
dense_retriever = faiss_store.as_retriever()
sparse_retriever = BM25Retriever.from_documents(docs)
sparse_retriever.k = 3

hybrid_retriever = EnsembleRetriever(
    retrievers=[dense_retriever, sparse_retriever],
    weights=[0.7, 0.3],
)
def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)

# LCEL replacement for the legacy create_retrieval_chain / create_stuff_documents_chain
rag_chain = (
    {"context": hybrid_retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

`EnsembleRetriever` merges the ranked lists with **weighted Reciprocal Rank Fusion**:

$$\text{score}(d) = \sum_{r} w_r \cdot \frac{1}{c + \text{rank}_r(d)}$$

with a default constant $c = 60$. With `weights=[0.7, 0.3]`, dense ranks count more than BM25 ranks. Tune the weights on an evaluation set: raise the BM25 weight for corpora full of codes, names and IDs.

This differs from the weighted-score fusion in `reference/SOURANGSHUPAL-LANGCHAIN-EXTRACT.md`, which normalizes raw scores with min-max and combines them with `alpha`. RRF only needs ranks, so it is less sensitive to score scales.

The notebook then wraps the hybrid retriever in `create_retrieval_chain` (legacy `langchain.chains` API, moved out of `langchain` in 1.x; the snippet above shows the LCEL form) and prints both `response["answer"]` and `response["context"]`, which is handy for checking what was retrieved.

---

## 6. LLM Listwise Reranking (`2-reranking.ipynb`)

The notebook defines reranking as a second-stage filter: first a fast retriever (BM25, FAISS, hybrid) fetches top-k, then a more accurate model reorders them. It retrieves `k=8` from FAISS (comparing `all-MiniLM-L6-v2` and OpenAI embeddings) and asks a Groq LLM to return document indices **in ranked order**:

```text
Return a list of document indices in ranked order, starting from the most relevant.
Output format: comma-separated document indices (e.g., 2,1,3,0,...)
```

```python
indices = [int(x.strip()) - 1 for x in response.split(",") if x.strip().isdigit()]
reranked_docs = [retrieved_docs[i] for i in indices if 0 <= i < len(retrieved_docs)]
```

| Reranker | Cost | Output | Notes |
|----------|------|--------|-------|
| LLM listwise (this notebook) | 1 LLM call for all candidates | Ordered indices | Parsing must validate indices; the model may drop or repeat indices |
| LLM pointwise (Telusko) | 1 call rating each candidate 0–10 | Scores | Easy to apply a minimum-score cutoff |
| Local cross-encoder (`BAAI/bge-reranker-base`) | Free, fast | Scores | Best default for an open-weight stack |

**Parsing pitfall:** if the LLM returns text like `"The order is 2, 1, 3"`, `isdigit()` drops nothing harmful here, but duplicates or out-of-range indices must be filtered (the notebook checks `0 <= i < len`). Also append any candidates the model omitted if you need a fixed top-k.

---

## 7. MMR (`3-mmr.ipynb`)

*MMR is a diversity-aware retrieval technique that balances relevance and novelty.*

$$\text{MMR} = \arg\max_{d_i \in R \setminus S}\left[\lambda \cdot \text{Sim}(d_i, q) - (1-\lambda)\cdot \max_{d_j \in S}\text{Sim}(d_i, d_j)\right]$$

```python
retriever = vectorstore.as_retriever(search_type="mmr", search_kwargs={"k": 3})
def format_docs(docs):
    return "\n\n".join(d.page_content for d in docs)

# LCEL replacement for the legacy create_retrieval_chain / create_stuff_documents_chain
rag_chain = (
    {"context": retriever | format_docs, "question": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)
```

Useful `search_kwargs`: `fetch_k` (candidates pulled before MMR selection, default 20) and `lambda_mult` (default 0.5; 1.0 = pure relevance, 0.0 = pure diversity).

---

## 8. End-to-End Project: RAG Graph with a ReAct Responder (`endtoendproject/src/`)

The project is split into `config/`, `document_ingestion/`, `vectorstore/`, `state/`, `node/`, `graph_builder/`, plus `streamlit_app.py`. Its graph is `retriever → responder`, but the responder is itself a **ReAct agent**:

- `retrieve_docs` runs the classic retriever and stores `retrieved_docs`.
- `generate_answer` lazily builds the legacy prebuilt `create_react_agent(llm, tools=[retriever, wikipedia])` (current API: `create_agent`) with the prompt *"Prefer 'retriever' for user-provided docs; use 'wikipedia' for general knowledge."*
- The retriever tool formats up to 8 docs as `[i] title\ncontent`.

This is a hybrid of fixed RAG (always retrieve first) and agentic RAG (the agent can search again or fall back to Wikipedia). Watch out: the responder re-retrieves through its own tool, so the first node's `retrieved_docs` may not be what the agent finally used. Log the agent's tool calls if you need to know the real sources.

---

## Next Steps

- [Corrective, Adaptive & Agentic RAG graphs](CORRECTIVE-ADAPTIVE-AGENTIC-RAG-GRAPHS.md)
- Run `python3 scripts/verify_bootcamp_round4.py`
