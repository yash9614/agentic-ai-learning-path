# Wipro AI/ML Engineer — Interview Question Set

> Source: a publicly shared interview-experience post ("Wipro Interview Experience, AI/ML Engineer") with three rounds and 24 questions. It is **not** an official Wipro publication, so treat the questions as reported, not confirmed.
>
> How to use: each answer starts with a **30-second answer** you can say out loud, then goes deeper, with an industry example from client-delivery work (retail, telecom, insurance, healthcare, manufacturing), trade-offs, likely follow-ups and what interviewers look for. Questions that overlap with the [JPMorgan Applied AI/ML interview set](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md) take a different angle here and link there for the rest.

## Contents

- [Round 1 — Technical: Python & AI/ML](#round-1--technical-python--aiml)
  - [Q1. Supervised vs unsupervised learning](#q1-explain-the-difference-between-supervised-and-unsupervised-learning)
  - [Q2. How the Transformer architecture works](#q2-how-does-the-transformer-architecture-work)
  - [Q3. BERT architecture and its limitations](#q3-explain-bert-architecture-and-its-limitations)
  - [Q4. Classification vs regression](#q4-what-is-the-difference-between-classification-and-regression)
  - [Q5. Feature engineering techniques](#q5-explain-different-feature-engineering-techniques)
  - [Q6. Overfitting and underfitting](#q6-how-do-you-handle-overfitting-and-underfitting)
  - [Q7. End-to-end architecture of a GenAI project](#q7-explain-the-end-to-end-architecture-of-a-genai-project)
- [Round 2 — GenAI, RAG & Coding](#round-2--genai-rag--coding)
  - [Q8. Complete RAG architecture](#q8-explain-the-complete-rag-architecture)
  - [Q9. Why vector databases](#q9-why-do-we-need-vector-databases)
  - [Q10. Document chunking strategies](#q10-what-are-different-document-chunking-strategies)
  - [Q11. Choosing chunk size and overlap](#q11-how-do-you-choose-chunk-size-and-overlap)
  - [Q12. Reranking](#q12-what-is-reranking-and-why-is-it-required)
  - [Q13. RAG vs fine-tuning](#q13-rag-vs-fine-tuning-when-would-you-choose-each)
  - [Q14. LoRA and QLoRA](#q14-explain-lora-and-qlora)
  - [Q15. Evaluating RAG applications](#q15-how-do-you-evaluate-rag-applications)
  - [Q16. Deploying and monitoring ML/GenAI models](#q16-how-would-you-deploy-and-monitor-mlgenai-models-in-production)
  - [Q17. Second-largest element in a list](#q17-find-the-second-largest-element-in-a-list)
  - [Q18. Flatten a nested list](#q18-flatten-a-nested-list)
  - [Q19. Maximum element in an array](#q19-find-the-maximum-element-in-an-array)
- [Round 3 — Client / Managerial Discussion](#round-3--client--managerial-discussion)
  - [Q20. Your GenAI project architecture end to end](#q20-explain-your-genai-project-architecture-end-to-end)
  - [Q21. GenAI POC to production](#q21-how-would-you-convert-a-genai-poc-into-a-production-ready-application)
  - [Q22. Optimising LLM latency and token consumption](#q22-how-do-you-optimize-llm-latency-and-token-consumption)
  - [Q23. Cloud deployment and MLOps experience](#q23-explain-your-experience-with-cloud-deployment-and-mlops)
  - [Q24. Model failures and poor prediction accuracy](#q24-how-would-you-handle-model-failures-and-poor-prediction-accuracy)

---

## Round 1 — Technical: Python & AI/ML

### Q1. Explain the difference between supervised and unsupervised learning

**30-second answer.** Supervised learning trains on labelled examples, pairs of inputs and known outputs, to predict labels (classification) or numbers (regression). Unsupervised learning works on unlabelled data and finds structure: clusters, lower-dimensional representations, anomalies or association rules. Supervised models are judged against the known answers; unsupervised results are judged by internal measures and business usefulness.

```mermaid
flowchart TD
    D["Data"] --> L{"Are labels<br/>available?"}
    L -->|"yes"| S["Supervised learning"]
    L -->|"no"| U["Unsupervised learning"]
    L -->|"few labels +<br/>many unlabelled"| SS["Semi-supervised /<br/>self-supervised"]
    S --> C["Classification:<br/>spam, churn, defect"]
    S --> R["Regression:<br/>demand, price, remaining life"]
    U --> K["Clustering:<br/>customer segments"]
    U --> DR["Dimensionality reduction:<br/>PCA, UMAP"]
    U --> AN["Anomaly detection"]
    U --> AR["Association rules"]
    SS --> LM["Self-supervised pretraining<br/>of LLMs (next-token, masked)"]
```

**Depth.**

| | Supervised | Unsupervised |
| --- | --- | --- |
| Data | Labelled $(x, y)$ | Unlabelled $x$ |
| Goal | Learn mapping $x \to y$ | Discover structure in $x$ |
| Typical algorithms | Linear/logistic regression, decision trees, random forests, gradient boosting, neural networks | k-means, hierarchical clustering, DBSCAN, PCA, autoencoders, isolation forest, Apriori |
| Evaluation | Accuracy, F1, ROC-AUC, RMSE on held-out labelled data | Silhouette score, reconstruction error, stability, expert review |
| Cost driver | Labelling | Interpretation and validation of discovered patterns |

- **Semi-supervised learning** uses a small labelled set plus many unlabelled examples.
- **Self-supervised learning** creates labels from the data itself, for example predicting the next token or a masked token. LLM pretraining is self-supervised.
- **Reinforcement learning** learns from rewards rather than labels.

**Industry example.** A telecom client wants to reduce churn. Supervised: a gradient-boosted classifier predicts which customers will leave next month, trained on past churn labels. Unsupervised: k-means segments customers by usage and complaints so marketing can design offers per segment, without any labels.

**Trade-offs.** Supervised learning gives measurable accuracy but needs labelled data, which can be expensive; unsupervised learning needs no labels but results can be hard to interpret and validate.

**Follow-ups.** How do you evaluate clustering without labels? What is self-supervised learning? When would you use semi-supervised learning?

**What interviewers look for.** The role of labels, examples of each, how each is evaluated, and awareness of self-supervised pretraining.

---

### Q2. How does the Transformer architecture work?

**30-second answer.** A Transformer turns tokens into embeddings, adds positional information, and passes them through stacked blocks. Each block has multi-head self-attention, which lets every token look at other tokens and weigh them by relevance, followed by a position-wise feed-forward network, with residual connections and layer normalisation around both. Because attention processes all positions in parallel, Transformers train efficiently and capture long-range dependencies, unlike recurrent networks.

```mermaid
flowchart TB
    IN["Input tokens"] --> EMB["Token embeddings"]
    POS["Positional encoding<br/>(sinusoidal, learned, or RoPE)"] --> ADD(("+"))
    EMB --> ADD
    subgraph BLK["Transformer block (repeated N times)"]
        LN1["Layer norm"] --> MHA["Multi-head self-attention<br/>softmax(QKᵀ / √dₖ) V"]
        MHA --> R1(("+ residual"))
        R1 --> LN2["Layer norm"]
        LN2 --> FFN["Feed-forward network<br/>(per position)"]
        FFN --> R2(("+ residual"))
    end
    ADD --> LN1
    R2 --> OUT["Output projection:<br/>next-token logits or task head"]
```

(The diagram shows the pre-norm layout common in modern LLMs; the original Transformer applied layer norm after the residual addition.)

**Depth.**

- **Embeddings and positions.** Token embeddings carry meaning; positional information is needed because attention itself has no notion of order. Options include sinusoidal encodings, learned positions and rotary position embeddings (RoPE).
- **Self-attention.** Each token produces a query, key and value: $Q = XW_Q$, $K = XW_K$, $V = XW_V$.

$$
\mathrm{Attention}(Q, K, V) = \mathrm{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V
$$

  Dividing by $\sqrt{d_k}$ keeps dot products from growing with dimension and saturating the softmax.
- **Multi-head.** Several attention heads run in parallel on different projections, so the model can attend to different kinds of relationships, and their outputs are concatenated and projected.
- **Feed-forward network.** Two linear layers with a nonlinearity, applied to each position independently.
- **Residual connections and layer norm** stabilise training of deep stacks.
- **Variants.** Encoder-only (BERT), decoder-only with causal masking (GPT-style LLMs), encoder-decoder (T5). See [JPMorgan R1-Q4](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r1-q4-bert-vs-gpt-what-are-the-architectural-differences).
- **Cost.** Standard attention is $O(n^2)$ in sequence length $n$, which limits very long contexts; efficient attention variants and long-context models address this.

**Industry example.** A healthcare client extracts diagnoses and medications from discharge summaries. A Transformer encoder produces contextual representations for named-entity recognition, while a decoder-only LLM drafts summaries; both rely on the same attention mechanism.

**Trade-offs.** Attention captures long-range dependencies and parallelises well, but memory and compute grow quadratically with sequence length; larger models are more capable but costlier to serve.

**Follow-ups.** Why positional encoding? Why multiple heads? Why divide by $\sqrt{d_k}$? How does causal masking work? Transformers vs RNNs?

**What interviewers look for.** The block structure, the attention formula, the role of positions, residuals and normalisation, and the quadratic cost.

---

### Q3. Explain BERT architecture and its limitations

**30-second answer.** BERT is a stack of Transformer encoder layers trained with masked language modelling: some tokens are replaced with `[MASK]` and the model predicts them using context from both sides. This gives strong bidirectional representations for understanding tasks such as classification, named-entity recognition and extractive question answering. Its main limitations: it is not designed to generate free text, the original models are limited to 512 tokens, pretraining with `[MASK]` differs from fine-tuning and inference, and full attention scales quadratically with length.

**Depth.**

- **Input.** WordPiece tokens plus `[CLS]` at the start and `[SEP]` between segments; token, position and segment embeddings are summed.
- **Encoder stack.** BERT-base has 12 layers, 12 heads and hidden size 768; BERT-large has 24 layers, 16 heads and hidden size 1024.
- **Pretraining.** Masked language modelling (MLM) and, in the original paper, next sentence prediction (later work found NSP less useful).
- **Fine-tuning.** Add a small head: `[CLS]` for classification, per-token labels for NER, start/end positions for extractive QA.

| Limitation | Why it matters | Common mitigation |
| --- | --- | --- |
| Not generative | Cannot naturally write long free-form answers | Use decoder-only LLMs for generation; use BERT for understanding |
| 512-token limit (original BERT) | Long documents must be split | Chunk documents; long-context encoders such as Longformer |
| Pretrain/fine-tune mismatch | `[MASK]` never appears during fine-tuning | Later models changed objectives (e.g. replaced-token detection in ELECTRA) |
| Quadratic attention | Cost grows with sequence length | Efficient attention, chunking |
| Fixed vocabulary / domain shift | Domain terms split into many subwords | Domain-adapted models (e.g. BioBERT, SciBERT) or continued pretraining |
| Independent mask predictions | MLM predicts masked tokens independently given the rest | Acceptable for understanding tasks |

For the encoder vs decoder comparison with GPT, see [JPMorgan R1-Q4](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r1-q4-bert-vs-gpt-what-are-the-architectural-differences).

**Industry example.** An insurance client classifies claim notes into claim types and extracts policy numbers. A BERT-style model fine-tuned for classification and NER works well on short notes; for notes longer than 512 tokens, the pipeline splits text into sections, and for drafting reply letters a decoder-only LLM is used instead.

**Trade-offs.** BERT-style encoders are smaller and cheaper to fine-tune and serve than large generative LLMs, and strong for classification and retrieval, but they do not generate and have short context limits.

**Follow-ups.** What is WordPiece? Why is `[CLS]` used for classification? How would you handle documents longer than 512 tokens? BERT vs RoBERTa?

**What interviewers look for.** Encoder-only and bidirectional attention, MLM, and a clear list of limitations with mitigations.

---

### Q4. What is the difference between classification and regression?

**30-second answer.** Both are supervised learning. Classification predicts a category, such as fraud or not fraud, or one of several product types; regression predicts a continuous number, such as price, demand or remaining useful life. They differ in output type, loss functions (cross-entropy vs MSE/MAE) and evaluation metrics (accuracy, F1, AUC vs MAE, RMSE, $R^2$).

| | Classification | Regression |
| --- | --- | --- |
| Output | Discrete class label (and class probabilities) | Continuous value |
| Examples | Churn yes/no, defect type, ticket category | Sales forecast, claim amount, temperature |
| Common losses | Binary / categorical cross-entropy | MSE, MAE, Huber |
| Metrics | Accuracy, precision, recall, F1, ROC-AUC, PR-AUC | MAE, RMSE, MAPE, $R^2$ |
| Output layer | Sigmoid (binary) or softmax (multi-class) | Linear |
| Algorithms | Logistic regression, trees, boosting, SVMs, neural networks | Linear regression, trees, boosting, neural networks |

**Depth.**

- Logistic regression is a classifier despite its name: it models the probability of a class.
- A regression output can be turned into classes by thresholding, for example flagging machines whose predicted remaining life is below a limit.
- Ordinal targets (low/medium/high) sit between the two and can be treated as classification or ordinal regression.

**Industry example.** A manufacturing client uses classification to decide whether a part is defective from inspection images, and regression to predict the remaining useful life of a machine in hours for maintenance planning.

**Trade-offs.** Classification metrics depend on the threshold and class balance; regression errors must be interpreted in the units of the target, and outliers can dominate MSE.

**Follow-ups.** Why is logistic regression called regression? Which metric for imbalanced classes? How do you evaluate a forecast?

**What interviewers look for.** Output type, matching losses and metrics, and examples.

---

### Q5. Explain different feature engineering techniques

**30-second answer.** Feature engineering turns raw data into inputs that help a model learn: handling missing values, encoding categorical variables, scaling numeric features, creating new features such as ratios, aggregates and date parts, transforming skewed distributions, selecting useful features and reducing dimensionality. It must be fitted on training data only to avoid leakage, and pipelines make it reproducible.

**Depth.**

| Technique | What it does | Notes |
| --- | --- | --- |
| Missing-value handling | Impute (median, mode, model-based) or add missing indicators | Choose based on why values are missing |
| Categorical encoding | One-hot, ordinal, target/frequency encoding | Target encoding must be done within cross-validation folds to avoid leakage |
| Scaling | Standardisation, min-max | Important for distance-based and gradient-based models; trees are mostly insensitive |
| Transformations | Log, Box-Cox, Yeo-Johnson | Reduce skew |
| Feature creation | Ratios, differences, interactions, aggregates, rolling windows | Often the biggest gain in tabular problems |
| Date/time features | Day of week, month, holidays, time since event | Useful for demand and churn |
| Text features | TF-IDF, embeddings | For classical models on text |
| Outlier handling | Capping/winsorising, robust scaling | Check whether outliers are errors or real |
| Feature selection | Filter (correlation, mutual information), wrapper (RFE), embedded (L1, tree importance) | Reduces overfitting and cost |
| Dimensionality reduction | PCA, embeddings | Helps visualisation and some models |

- **Leakage.** Any statistic used in preprocessing (means, encodings, scalers) must come from the training split only; for time series, features must use only information available at prediction time.
- **Pipelines.** Use `sklearn.pipeline.Pipeline` and `ColumnTransformer` so preprocessing is fitted and applied consistently in training and serving.

**Industry example.** For a retail demand-forecasting project, useful features include lag sales (last week, last year), rolling averages, promotion flags, holiday indicators, price relative to category average, and store-level aggregates, all computed only from data before the forecast date.

**Trade-offs.** More features can improve accuracy but add noise, leakage risk and serving complexity; deep learning on unstructured data learns features automatically but tabular problems still benefit from good features.

**Follow-ups.** How do you handle high-cardinality categories? What is target leakage? One-hot vs target encoding?

**What interviewers look for.** A structured list of techniques, leakage awareness, and examples tied to a business problem.

---

### Q6. How do you handle overfitting and underfitting?

**30-second answer.** Overfitting means the model learns the training data, including noise, and performs much worse on new data: high training score, low validation score. Underfitting means the model is too simple or undertrained and does poorly on both. For overfitting: more or better data, simpler models, regularisation, dropout, early stopping, cross-validation and feature selection. For underfitting: more informative features, a more complex model, less regularisation and longer training.

```mermaid
flowchart TD
    A["Compare training vs<br/>validation performance"] --> B{"Both poor?"}
    B -->|"yes"| U["Underfitting"]
    B -->|"no"| C{"Training good but<br/>validation much worse?"}
    C -->|"yes"| O["Overfitting"]
    C -->|"no"| G["Good fit: check test set once"]
    U --> U1["Add features, increase capacity,<br/>reduce regularisation,<br/>train longer, tune learning rate"]
    O --> O1["More data / augmentation,<br/>regularisation, dropout,<br/>early stopping, fewer features,<br/>simpler model, cross-validation"]
```

**Depth.**

| | Underfitting | Overfitting |
| --- | --- | --- |
| Training error | High | Low |
| Validation error | High | High |
| Bias / variance | High bias | High variance |
| Typical cause | Model too simple, too much regularisation, too few epochs | Model too complex, too little data, leakage in features |

- **Regularisation.** L2 (ridge) penalises large weights; L1 (lasso) can drive weights to zero and select features; dropout randomly disables units during training.
- **Early stopping.** Stop when validation loss stops improving.
- **Cross-validation.** Estimates generalisation more reliably than a single split; use time-based splits for temporal data.
- **Data.** More data or augmentation; check label quality.
- **Learning curves.** Plot training and validation error against training size or epochs to diagnose.

**Industry example.** A manufacturing defect classifier reaches very high training accuracy but much lower validation accuracy. Fixes: augment images (flips, lighting changes), add dropout and weight decay, use early stopping, and check that images of the same part do not appear in both training and validation splits.

**Trade-offs.** Stronger regularisation reduces overfitting but can cause underfitting; more complex models can fit better but need more data.

**Follow-ups.** Bias-variance trade-off? How does dropout work at inference? How do you detect leakage?

**What interviewers look for.** Diagnosis from training vs validation performance, and remedies matched to each case.

---

### Q7. Explain the end-to-end architecture of a GenAI project

**30-second answer.** A GenAI project starts with the use case, success metrics and risk constraints. Data is collected, cleaned and, for RAG, chunked, embedded and indexed. The application layer builds prompts, retrieves context, calls the model through a gateway, and may orchestrate tools or agents. Outputs pass through guardrails and, where needed, human review. The system is evaluated before release and deployed with monitoring, feedback loops, cost controls and CI/CD.

```mermaid
flowchart LR
    subgraph DATA["Data layer"]
        SRC["Sources: documents,<br/>databases, APIs"] --> ING["Ingestion: parse,<br/>clean, chunk"]
        ING --> EMB["Embeddings"]
        EMB --> VDB[("Vector DB +
metadata")]
    end
    subgraph APP["Application layer"]
        UI["UI / API"] --> GR1["Input guardrails<br/>+ PII masking"]
        GR1 --> ORC["Orchestration:<br/>prompt, retrieval, tools/agents"]
        ORC --> VDB
        ORC --> GW["Model gateway:<br/>routing, caching, fallback"]
        GW --> LLM["LLM (open-weight on<br/>Groq / HF, or hosted)"]
        LLM --> GR2["Output guardrails:<br/>grounding, format, safety"]
    end
    GR2 --> UI
    subgraph OPS["Evaluation & operations"]
        EVAL["Eval sets, RAGAS,<br/>LLM-as-judge"]
        OBS["Tracing, latency,<br/>tokens, cost, feedback"]
        CI["CI/CD, versioning,<br/>rollback"]
    end
    ORC -.-> OBS
    GR2 -.-> EVAL
```

**Depth: phases.**

1. **Discovery.** Define the task, users, quality bar, latency and cost targets, data sensitivity and compliance needs.
2. **Data.** Collect and clean sources; decide between prompting, RAG, fine-tuning or a combination ([Q13](#q13-rag-vs-fine-tuning-when-would-you-choose-each)).
3. **Model selection.** Compare open-weight models (for example served on Groq or Hugging Face) and hosted models on quality, latency, cost and data-residency needs.
4. **Application.** Prompt templates, retrieval, tool calling, orchestration (LangChain / LangGraph), memory.
5. **Guardrails and HITL.** Input/output checks, citations, human review for high-impact outputs.
6. **Evaluation.** Golden datasets, retrieval and generation metrics, regression tests.
7. **Deployment.** Containerised services, autoscaling, secrets management, CI/CD.
8. **Monitoring and improvement.** Traces, feedback, drift, cost dashboards, periodic re-evaluation.

**Industry example.** An insurance claims RAG assistant: policy documents and claims guidelines are ingested and indexed; adjusters ask questions; the assistant retrieves relevant clauses, answers with citations, refuses when evidence is missing, and logs traces for review. Claims decisions remain with adjusters.

**Trade-offs.** RAG adds infrastructure but keeps knowledge current and traceable; fine-tuning can improve style or format but needs data and retraining; more guardrails add safety and latency.

**Follow-ups.** How do you choose the model? How do you handle document updates? How do you estimate cost per request?

**What interviewers look for.** A complete flow from use case to monitoring, not just the model call, and awareness of evaluation and operations.

---
## Round 2 — GenAI, RAG & Coding

### Q8. Explain the complete RAG architecture

**30-second answer.** RAG has an offline indexing pipeline and an online query pipeline. Offline: load documents, parse and clean them, split them into chunks, create embeddings and store them with metadata in a vector database, often alongside a keyword index. Online: process the question, retrieve candidate chunks (dense, keyword or hybrid), rerank them, build a prompt with the top chunks, generate an answer with citations, and check that the answer is grounded. Access control, freshness and evaluation wrap both pipelines.

The full pipeline diagram with hybrid retrieval and reranking is in [JPMorgan R1-Q6](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r1-q6-explain-rag-architecture-and-retrieval-strategies). This answer focuses on the stages and the decisions in each.

| Stage | Decisions | Common problems |
| --- | --- | --- |
| Ingestion | Connectors, parsing PDFs/HTML/tables, OCR for scans | Lost table structure, headers/footers as noise |
| Chunking | Strategy, size, overlap ([Q10](#q10-what-are-different-document-chunking-strategies), [Q11](#q11-how-do-you-choose-chunk-size-and-overlap)) | Chunks that split answers across boundaries |
| Embedding | Model choice, dimension, normalisation | Domain vocabulary, multilingual content |
| Indexing | Vector DB, ANN index, metadata, keyword index | Slow updates, missing metadata filters |
| Query processing | Rewrite, expand, decompose, route | Vague or multi-part questions |
| Retrieval | Dense, BM25, hybrid fusion, filters | Missed exact terms, irrelevant chunks |
| Reranking | Cross-encoder reranker, top-k ([Q12](#q12-what-is-reranking-and-why-is-it-required)) | Added latency |
| Generation | Prompt with context and citation rules, refusal policy | Hallucination, ignoring context |
| Post-processing | Citation check, guardrails, formatting | Unsupported claims |
| Operations | Evaluation, monitoring, re-indexing | Stale index, quality regressions |

**Industry example.** A telecom support chatbot answers questions about plans and troubleshooting guides. Documents are parsed from the knowledge base nightly, chunked by section, embedded with an open-weight embedding model, and stored with metadata such as product and last-updated date. At query time, hybrid retrieval plus reranking finds the right article, and the bot answers with a link to the source article or hands off to a human agent.

**Trade-offs.** More stages (hybrid retrieval, reranking, query rewriting) improve quality but add latency, cost and maintenance.

**Follow-ups.** How do you handle tables? How do you update or delete documents in the index? How do you enforce permissions?

**What interviewers look for.** Both pipelines, the purpose of each stage, and operational concerns such as freshness, access control and evaluation.

Deeper: [RAG Fundamentals, Embeddings & Chunking](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md), [Production RAG: Hybrid, Rerank & Eval](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md).

---

### Q9. Why do we need vector databases?

**30-second answer.** Embeddings turn text into vectors where similar meanings are close. A vector database stores these vectors with their metadata and finds the nearest vectors to a query quickly using approximate nearest neighbour indexes such as HNSW or IVF, which would be too slow with brute-force comparison at scale. It also supports metadata filtering, updates and deletes, persistence, scaling and access control, which a plain array or file of embeddings does not handle well.

**Depth.**

| Need | How a vector database helps |
| --- | --- |
| Fast similarity search | ANN indexes (HNSW, IVF, product quantization) trade a little recall for large speed gains |
| Metadata filtering | Filter by tenant, date, product, permissions before or during search |
| CRUD and freshness | Insert, update and delete vectors as documents change |
| Scale | Sharding, replication, persistence |
| Hybrid search | Some combine vector and keyword search |

- **Vector store vs vector database.** A vector store or library (for example FAISS) provides indexing and search; a vector database adds persistence, metadata management, updates, scaling and access control. pgvector adds vector search to PostgreSQL, which is useful when relational data and vectors should live together.
- **Distance metrics.** Cosine, dot product, Euclidean; match the embedding model.
- **Recall vs latency.** ANN parameters (for example HNSW `ef_search`) trade recall for speed.

**Industry example.** A healthcare provider indexes clinical guidelines and formularies. The vector database filters by specialty and document version, so a query from a cardiology team retrieves current cardiology guidance, and outdated versions are deleted when documents are replaced.

**Trade-offs.** Managed vector databases reduce operations work but add cost and vendor dependence; pgvector reuses existing Postgres operations; FAISS is fast but needs extra work for persistence and metadata.

**Follow-ups.** HNSW vs IVF? How do you filter by permissions? When is brute-force search fine?

**What interviewers look for.** ANN search, metadata filtering, lifecycle management, and when a simpler option is enough.

Deeper: [Vector Store vs Vector Database](../04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md#2-vector-store-vs-vector-database-23-vectorstorevsvectordatabasespdf), [pgvector with LangChain](../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md).

---

### Q10. What are different document chunking strategies?

**30-second answer.** Chunking splits documents into pieces that are embedded and retrieved. Common strategies: fixed-size chunks by characters or tokens, recursive splitting that tries paragraphs, then sentences, then words, structure-aware splitting by Markdown headings, HTML or code, semantic chunking that splits where meaning changes, document-based chunking that keeps logical units, and parent-child (small-to-big) retrieval where small chunks are searched but larger parent sections are returned. Late chunking embeds the long document first and pools token embeddings per chunk, so each chunk keeps document context.

```mermaid
flowchart TD
    D["Document"] --> T{"What kind of<br/>document?"}
    T -->|"Plain text,<br/>uniform"| F["Fixed-size or<br/>recursive splitting"]
    T -->|"Markdown, HTML,<br/>code, manuals"| S["Structure-aware:<br/>split on headings,<br/>sections, functions"]
    T -->|"Long prose with<br/>topic shifts"| SEM["Semantic chunking:<br/>split where embedding<br/>similarity drops"]
    T -->|"Needs precise match<br/>+ broad context"| PC["Parent-child:<br/>search small chunks,<br/>return parent section"]
    T -->|"Chunks lose context<br/>(pronouns, references)"| LC["Late chunking or<br/>contextual chunk headers"]
    F --> E["Evaluate retrieval on<br/>a question set"]
    S --> E
    SEM --> E
    PC --> E
    LC --> E
```

| Strategy | How it works | Pros | Cons |
| --- | --- | --- | --- |
| Fixed-size | Cut every N characters/tokens, optional overlap | Simple, predictable | Can cut sentences and tables |
| Recursive character | Split by paragraph, then sentence, then word until under the limit | Keeps natural boundaries | Still ignores document structure |
| Structure-aware | Split on headings, sections, HTML tags, code blocks | Preserves logical units | Uneven chunk sizes |
| Semantic | Split where consecutive sentence embeddings become dissimilar | Coherent topics | Extra embedding cost, threshold tuning |
| Document-based | One chunk per page, slide or record | Natural units | Pages can be too large or too small |
| Parent-child | Index small chunks linked to larger parents | Precise retrieval with full context | More storage and logic |
| Late chunking | Embed the whole document with a long-context model, then pool per chunk | Chunk vectors carry surrounding context | Needs a long-context embedding model |

**Industry example.** Manufacturing equipment manuals have numbered sections, warnings and tables. Structure-aware chunking by section keeps a warning with its procedure; parent-child retrieval returns the whole procedure when a small step matches. Insurance policy documents benefit from keeping each clause together.

**Trade-offs.** Smarter chunking can improve retrieval but adds processing cost and complexity; simple recursive splitting is a strong baseline.

**Follow-ups.** How do you chunk tables? How do you keep metadata such as section titles? What is contextual retrieval?

**What interviewers look for.** Several strategies with pros and cons, and choosing based on document type and evaluation.

Deeper: [Chunking Strategies Compared](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md#4-chunking-strategies-compared), [Semantic Chunking](../04-agentic-rag/LANGSMITH-EVALUATION-VECTOR-STORES-AND-SEMANTIC-CHUNKING.md#4-semantic-chunking-1-semantichunkingipynb-33-semanticchunkingpdf).

---

### Q11. How do you choose chunk size and overlap?

**30-second answer.** There is no universal best size; it is an empirical choice driven by evaluation. Small chunks give precise matches but can lose context; large chunks keep context but mix topics and dilute the embedding. Start from a baseline suited to the embedding model and document type, try a few sizes and overlaps, and compare retrieval metrics such as recall@k and context precision, plus answer quality, latency and token cost. Overlap (often a small fraction of the chunk size) helps when answers cross chunk boundaries.

**Depth.**

1. **Constraints.** The embedding model's maximum input length; the LLM context budget for the retrieved chunks; document structure.
2. **Baseline.** Start with recursive splitting at a moderate size, for example a few hundred tokens, with a small overlap.
3. **Experiment.** Try several sizes (smaller and larger) and overlaps (none, small, moderate) on a labelled question set.
4. **Measure.** Retrieval recall@k, context precision/recall, answer faithfulness, latency and tokens per query.
5. **Adjust by content.** FAQs and short records suit smaller chunks; narrative or legal text may need larger chunks or parent-child retrieval.
6. **Re-evaluate** when documents, embedding models or question types change.

| Choice | Effect |
| --- | --- |
| Smaller chunks | More precise retrieval, more chunks to index, risk of missing context |
| Larger chunks | More context per chunk, less precise embeddings, more tokens per retrieved chunk |
| More overlap | Fewer boundary misses, more storage and duplicate content |

**Industry example.** For an insurance claims assistant, policy clauses are short and self-contained, so smaller clause-level chunks work well; claims-handling procedures span several steps, so parent-child retrieval keeps the full procedure. The choice is confirmed by comparing recall on a set of adjuster questions.

**Trade-offs.** Larger chunks and overlap increase index size and prompt tokens; smaller chunks may need more retrieved chunks to cover an answer.

**Follow-ups.** How does chunk size interact with top-k? How do you evaluate chunking? What if answers span sections?

**What interviewers look for.** Treating chunk size as an evaluation-driven decision, and understanding the precision vs context trade-off.

---

### Q12. What is reranking, and why is it required?

**30-second answer.** Retrieval returns candidate chunks quickly, but the top results are not always the most relevant. Reranking takes the top candidates, often a few dozen, and reorders them with a more accurate but slower model, usually a cross-encoder that reads the query and each chunk together. It is required because first-stage retrieval uses bi-encoders or keyword scores that compare independently computed representations, which misses fine-grained query–document interactions; reranking improves precision of the few chunks that go into the prompt.

```mermaid
flowchart LR
    Q["Query"] --> BE["Bi-encoder:<br/>embed query"]
    BE --> VS[("Vector / hybrid
search")]
    D["Chunks embedded<br/>offline"] --> VS
    VS -->|"top 30–50 candidates"| CE["Cross-encoder reranker:<br/>score (query, chunk) pairs jointly"]
    Q --> CE
    CE -->|"top 3–5 reordered"| P["Prompt context"]
    P --> LLM["LLM answer<br/>with citations"]
```

| | Bi-encoder | Cross-encoder |
| --- | --- | --- |
| Input | Query and document encoded separately | Query and document encoded together |
| Precompute | Document embeddings computed offline | Nothing precomputed; every pair scored at query time |
| Speed | Fast, scales to millions of chunks | Slower, used on a small candidate set |
| Accuracy | Good | Usually better relevance |
| Role | First-stage retrieval | Reranking |

- **Open-weight rerankers.** For example `BAAI/bge-reranker-base` / `bge-reranker-v2-m3`, run locally with Hugging Face libraries.
- **Other rerankers.** LLM-based reranking (listwise prompts) and reciprocal rank fusion for combining rankings.
- **When it helps most.** Queries with exact constraints, similar-looking chunks, and when only a few chunks fit in the prompt.

**Industry example.** A retail customer-service assistant retrieves return-policy chunks for "Can I return a sale item bought online?" First-stage retrieval returns general return policies; the reranker promotes the chunk about sale items and online purchases, so the answer is specific.

**Trade-offs.** Reranking improves precision but adds latency and compute; reranking more candidates can help quality but costs more.

**Follow-ups.** Why not use a cross-encoder for the whole corpus? How many candidates should you rerank? How do you evaluate reranking (MRR, nDCG)?

**What interviewers look for.** Bi-encoder vs cross-encoder, the two-stage retrieve-then-rerank design, and the latency trade-off.

Deeper: [Two-Stage Retrieval: Retrieve Broadly, Rerank Precisely](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md#3-two-stage-retrieval-retrieve-broadly-rerank-precisely).

---
### Q13. RAG vs Fine-tuning: when would you choose each?

**30-second answer.** RAG adds external knowledge at query time, so it suits knowledge that changes, needs citations, or must respect access control. Fine-tuning changes the model's weights, so it suits teaching behaviour: style, format, domain language, or a specialised task. They solve different problems and are often combined: fine-tune for behaviour, use RAG for knowledge. Start with prompting and RAG, and fine-tune only when evaluation shows a gap.

```mermaid
flowchart TD
    S["What does the model lack?"] --> K{"Knowledge it<br/>doesn't have, or that changes?"}
    K -->|"yes"| R["RAG: retrieve from<br/>your documents"]
    K -->|"no"| B{"Behaviour problem:<br/>format, tone, domain task,<br/>prompt too long/costly?"}
    B -->|"yes"| P{"Good prompt /<br/>few-shot enough?"}
    P -->|"yes"| PR["Prompt engineering"]
    P -->|"no"| F["Fine-tune<br/>(LoRA / QLoRA)"]
    B -->|"no"| PR
    R --> C{"Still needs specific<br/>style or format?"}
    C -->|"yes"| BOTH["RAG + fine-tuning"]
    C -->|"no"| R
```

| | RAG | Fine-tuning |
| --- | --- | --- |
| Changes | The prompt (adds context) | Model weights |
| Best for | Up-to-date facts, private documents, citations | Style, format, terminology, task specialisation, shorter prompts |
| Updating knowledge | Re-index documents | Retrain |
| Traceability | Citations to sources | No built-in source |
| Access control | Filter documents per user | Knowledge is in the weights |
| Cost | Retrieval infrastructure, extra prompt tokens | Training data, compute, model hosting |
| Risks | Retrieval misses, irrelevant context | Overfitting, catastrophic forgetting, stale knowledge |

**Industry example.** A telecom support chatbot uses RAG over current plan documents and troubleshooting guides, because these change often and answers should cite sources. If the client also needs replies in a strict brand tone and a fixed ticket-summary format, a LoRA fine-tune on approved examples can teach that behaviour while RAG supplies the facts.

**Trade-offs.** RAG is easier to update and audit; fine-tuning can reduce prompt length and improve consistency but adds training and maintenance work.

**Follow-ups.** Can fine-tuning add knowledge? How do you evaluate each? When is prompt engineering enough?

**What interviewers look for.** Knowledge vs behaviour framing, citations and freshness, and combining both.

Deeper: [Prompt Engineering vs Fine-Tuning vs RAG](../01-foundations-agents/CUSTOMIZATION-RAG-PHASES-AND-AGENTIC-AI.md#1-prompt-engineering-vs-fine-tuning-vs-rag).

---

### Q14. Explain LoRA and QLoRA

**30-second answer.** LoRA (Low-Rank Adaptation) freezes the pretrained weights and trains small low-rank matrices added to selected layers. For a weight matrix $W_0 \in \mathbb{R}^{d \times k}$, LoRA learns $B \in \mathbb{R}^{d \times r}$ and $A \in \mathbb{R}^{r \times k}$ with $r \ll \min(d, k)$, so $W = W_0 + \frac{\alpha}{r} BA$ and only $r(d + k)$ parameters are trained per adapted matrix. QLoRA goes further: it stores the frozen base model in 4-bit NormalFloat (NF4), uses double quantisation of the quantisation constants, and paged optimizers to handle memory spikes, while training LoRA adapters in higher precision. Both make fine-tuning large models much cheaper.

```mermaid
flowchart LR
    X["Input x"] --> W0["Frozen pretrained weights W₀<br/>(QLoRA: stored in 4-bit NF4)"]
    X --> A["A: r × k<br/>(trainable)"]
    A --> B["B: d × r<br/>(trainable)"]
    B --> SC["Scale by α / r"]
    W0 --> SUM(("+"))
    SC --> SUM
    SUM --> H["Output h = W₀x + (α/r) BAx"]
```

**Depth.**

$$
W = W_0 + \frac{\alpha}{r} BA, \qquad \text{trainable parameters per matrix} = r(d + k)
$$

- **Example.** For $d = k = 4096$ and $r = 8$: full fine-tuning trains $4096 \times 4096 = 16{,}777{,}216$ parameters for that matrix; LoRA trains $8 \times (4096 + 4096) = 65{,}536$, about 0.4%.
- **Rank $r$.** Higher rank means more capacity and more parameters; typical values are small (for example 8–64).
- **Alpha $\alpha$.** Scales the adapter update; the ratio $\alpha / r$ controls its strength.
- **Target modules.** Often attention projections (query, value, sometimes key and output) and sometimes feed-forward layers.
- **Initialisation.** $A$ is randomly initialised and $B$ is zero, so training starts from the original model.
- **Merging.** After training, $BA$ can be merged into $W_0$ for inference with no extra latency, or adapters can be swapped per task.
- **QLoRA details.** NF4 is a 4-bit data type designed for normally distributed weights; double quantisation quantises the quantisation constants to save more memory; paged optimizers move optimizer state between GPU and CPU memory to avoid out-of-memory spikes. Computation is dequantised to higher precision.

**Industry example.** A healthcare client wants an open-weight LLM to write discharge summaries in its template. With limited GPU memory, QLoRA fine-tunes a LoRA adapter on de-identified examples; the adapter is small enough to store per client, and the base model stays shared.

**Trade-offs.** LoRA/QLoRA save memory and storage and reduce overfitting risk compared with full fine-tuning, but very low ranks may limit capacity; QLoRA's quantisation can slightly affect quality and training speed.

**Follow-ups.** How do you choose rank? Can adapters be merged? LoRA vs full fine-tuning quality? What is double quantisation?

**What interviewers look for.** The low-rank decomposition, parameter math, the meaning of rank and alpha, and QLoRA's three memory techniques.

---

### Q15. How do you evaluate RAG applications?

**30-second answer.** Evaluate retrieval and generation separately, then end to end. For retrieval: recall@k, precision@k, MRR and nDCG against labelled relevant chunks. For generation: faithfulness or groundedness to the retrieved context, answer relevance, and correctness against reference answers. RAGAS provides faithfulness, answer relevance, context precision and context recall. Add citation accuracy, refusal behaviour, latency, cost, and human review, and track results across versions with tools like LangSmith.

**Depth.**

| Level | Metrics | Question answered |
| --- | --- | --- |
| Retrieval | recall@k, precision@k, MRR, nDCG, context precision, context recall | Did we find the right chunks, and rank them well? |
| Generation | Faithfulness / groundedness, answer relevance, correctness | Is the answer supported by context and on topic? |
| Citations | Citation precision/recall, broken or missing citations | Do citations support the claims? |
| Robustness | Correct refusals on unanswerable questions, adversarial prompts | Does it fail safely? |
| Operations | P50/P95 latency, tokens and cost per query | Is it usable and affordable? |

- **Build an evaluation set.** Questions with reference answers and relevant source chunks, including edge cases and unanswerable questions.
- **LLM-as-judge.** Many RAG metrics use an LLM to judge; validate the judge against human labels and use open-weight judges where data cannot leave the environment.
- **Component experiments.** Change one thing at a time (chunk size, top-k, reranker) and compare.
- **Online.** User feedback, escalation rate, sampled trace review.

For general ML and LLM metrics, see [JPMorgan R1-Q7](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r1-q7-how-do-you-evaluate-ml-and-llm-model-performance).

**Industry example.** For an insurance claims assistant, evaluation questions come from real adjuster queries (anonymised). Low context recall points to chunking or retrieval problems; low faithfulness with good retrieval points to generation or prompt problems; citation checks confirm each claim maps to a policy clause.

**Trade-offs.** Automatic metrics are fast but approximate; human evaluation is reliable but slow; LLM judges scale but have biases.

**Follow-ups.** How do you separate retrieval failures from generation failures? How do you build a golden set? How do you evaluate citations?

**What interviewers look for.** Separate retrieval and generation evaluation, named metrics, and evaluation as a regression process.

Deeper: [RAGAS Evaluation (runnable)](../04-agentic-rag/RAGAS-EVALUATION-RUNNABLE.md), [RAG Evaluation Deep Dive](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md#6-rag-evaluation-deep-dive), [LangSmith RAG eval demo](../examples/langsmith-rag-eval/README.md).

---

### Q16. How would you deploy and monitor ML/GenAI models in production?

**30-second answer.** Package the model or application in a container, serve it behind an API with autoscaling, and release through CI/CD with staged rollouts and rollback. Monitor service health (latency, errors, throughput), data and prediction drift, and quality when labels or feedback arrive. For GenAI, also version prompts, indexes and model versions, trace each request, track token usage and cost, monitor retrieval quality, guardrail triggers and user feedback, and run evaluation sets before each release.

The MLOps deploy and monitor loop diagram is in [JPMorgan R2-Q7](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r2-q7-how-would-you-deploy-and-monitor-ml-models-using-mlops). This answer focuses on what changes for GenAI.

| Area | Classic ML | GenAI / RAG |
| --- | --- | --- |
| Artefacts to version | Data, code, model | Plus prompts, retrieval index, embedding model, guardrail config |
| Serving | Batch or online API | Token streaming, model gateway, rate limits, caching |
| Monitoring | Drift (e.g. PSI), accuracy when labels arrive | Plus faithfulness on sampled traces, retrieval hit rate, refusal rate, guardrail triggers, token cost |
| Failures | Wrong predictions | Hallucinations, retrieval misses, prompt injection, provider outages |
| Rollback | Previous model version | Previous prompt, index or model version |

**Industry example.** A manufacturing client deploys a defect classifier and a maintenance-manual assistant. The classifier is monitored for input drift from camera changes and for accuracy once inspected labels arrive. The assistant is monitored for retrieval misses, ungrounded answers in sampled traces, latency and cost per query; prompt and index changes go through evaluation before release.

**Trade-offs.** More monitoring gives earlier detection but adds cost and noise; staged rollouts reduce risk but slow delivery.

**Follow-ups.** How do you monitor LLM quality without labels? How do you roll back a prompt change? What alerts matter most?

**What interviewers look for.** Versioning, staged releases, monitoring beyond uptime, and GenAI-specific signals.

Deeper: [LLM Observability, Tracing & Monitoring](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

---
### Q17. Find the second-largest element in a list

**30-second answer.** Clarify first whether "second largest" must be distinct from the largest. For the distinct version, scan the list once while tracking the largest and second-largest values, skipping values equal to the largest: $O(n)$ time and $O(1)$ space. Handle empty lists, lists with fewer than two distinct values, duplicates and negative numbers.

```python
def second_largest_distinct(nums):
    """Second largest distinct value, or None if it does not exist."""
    first = second = None
    for x in nums:
        if first is None or x > first:
            if x != first:
                second = first
            first = x
        elif x != first and (second is None or x > second):
            second = x
    return second
```

**Depth and edge cases.**

| Input | Distinct second largest | Counting duplicates (sorted descending, index 1) |
| --- | --- | --- |
| `[3, 5, 1, 5, 2]` | 3 | 5 |
| `[5, 5, 3]` | 3 | 5 |
| `[7]` or `[]` | None | None |
| `[4, 4]` | None | 4 |
| `[-4, -1, -9]` | -4 | -4 |

- **Sorting approach.** `sorted(set(nums), reverse=True)[1]` is short but costs $O(n \log n)$ time and $O(n)$ space.
- **Initialising with negatives.** Do not initialise the largest with 0; use `None` or negative infinity so all-negative lists work.
- **Duplicates.** Ask the interviewer which definition they want; both are reasonable, but they differ on `[5, 5, 3]`.

**Complexity.** One-pass: $O(n)$ time, $O(1)$ space. Sorting: $O(n \log n)$ time.

**Follow-ups.** Find the k-th largest (heap or quickselect). Do it without sorting. What if the list contains non-numeric values?

**What interviewers look for.** Clarifying the duplicate rule, edge cases, and the one-pass solution with its complexity.

Practice: the `makan_m` repo's `python_tracker` has related array practice, including Striver's Largest Element and Second Largest Element problems.

---

### Q18. Flatten a nested list

**30-second answer.** Use recursion: for each item, if it is a list (or tuple), flatten it and add its elements; otherwise add the item. For very deep nesting, use an iterative version with an explicit stack to avoid Python's recursion limit. Keep strings as single values, because strings are iterable too.

```python
def flatten_recursive(items):
    out = []
    for item in items:
        if isinstance(item, (list, tuple)):
            out.extend(flatten_recursive(item))
        else:
            out.append(item)
    return out


def flatten_iterative(items):
    out = []
    stack = list(items)[::-1]
    while stack:
        item = stack.pop()
        if isinstance(item, (list, tuple)):
            stack.extend(list(item)[::-1])
        else:
            out.append(item)
    return out
```

Example: `[1, [2, [3, [4, 5]], 6], (7, [8]), "ab"]` becomes `[1, 2, 3, 4, 5, 6, 7, 8, "ab"]`.

**Depth and edge cases.**

- **Empty list** returns `[]`; empty nested lists such as `[[], [[]]]` also return `[]`.
- **Strings.** Checking `isinstance(item, Iterable)` would treat `"ab"` as iterable and recurse forever on single characters; check for list/tuple types instead.
- **Recursion depth.** Python's default recursion limit is around 1000 calls; nesting deeper than that raises `RecursionError`. The iterative stack version handled 3000 levels in the offline test.
- **Generators.** A generator version with `yield` / `yield from` avoids building the full output at once.

**Complexity.** $O(n)$ time where $n$ is the number of elements including nested containers; recursion uses $O(d)$ stack space for nesting depth $d$, and the iterative version uses $O(n)$ stack space in the worst case.

**Follow-ups.** Flatten only one level. Write a generator version. How do you handle dictionaries or mixed types?

**What interviewers look for.** Correct recursion, handling strings, and awareness of recursion limits.

---

### Q19. Find the maximum element in an array

**30-second answer.** Use Python's built-in `max()`, or write a loop that starts with the first element and replaces the best value whenever a larger one appears. Both are $O(n)$ time and $O(1)$ extra space. Handle the empty array, and do not assume the maximum is positive.

```python
def maximum_loop(nums):
    if not nums:
        raise ValueError("maximum of an empty list")
    best = nums[0]
    for x in nums[1:]:
        if x > best:
            best = x
    return best
```

**Depth and edge cases.**

| Input | Result |
| --- | --- |
| `[3, 9, 2]` | 9 |
| `[-8, -3, -5]` | -3 |
| `[42]` | 42 |
| `[]` | `ValueError` (same as `max()`) |

- **Do not start from 0** when all values can be negative.
- **Built-in vs manual.** `max()` is clear and implemented in C; interviewers often ask for the manual loop to see the logic.
- **Index of the maximum.** Track the index as well if the position is needed.

**Complexity.** $O(n)$ time, $O(1)$ space.

**Follow-ups.** Return the index of the maximum. Find maximum and minimum in one pass. Maximum in a stream.

**What interviewers look for.** Correct initialisation, empty input handling, and complexity.

Runnable versions of Q17–Q19 with offline tests: [`examples/wipro-interview-snippets/`](../examples/wipro-interview-snippets/README.md).

---

## Round 3 — Client / Managerial Discussion

Round 3 answers about your own experience work best in **STAR** form: **S**ituation, **T**ask, **A**ction, **R**esult. Worked examples are **examples to adapt**, built around projects in this repo. Replace bracketed placeholders with your own facts and measured results; do not present example numbers as real.

### Q20. Explain your GenAI project architecture end to end

**30-second answer.** Describe one project from user request to response: data sources and ingestion, chunking and indexing, retrieval and reranking, prompt and model, guardrails, evaluation, deployment and monitoring. Explain why you made key choices and what you would improve. Use the architecture in [Q7](#q7-explain-the-end-to-end-architecture-of-a-genai-project) as the outline.

**STAR template.**

- **Situation:** client or business problem, users, constraints.
- **Task:** your responsibility and success criteria.
- **Action:** architecture walkthrough, choices and trade-offs, evaluation.
- **Result:** "[your measured result]", lessons.

**Worked example (adapt it): RAG evaluation demo.**

- **Situation:** a retrieval assistant needed measurable quality before wider use. (See the [LangSmith RAG eval demo](../examples/langsmith-rag-eval/README.md).)
- **Task:** build and evaluate a small RAG pipeline on synthetic data.
- **Action:** traced retrieval, generation and the full pipeline separately; built a synthetic dataset; ran offline evaluation with custom evaluators and measured P50/P99 latency; optionally used an open-weight model on Groq.
- **Result:** "[your measured result, e.g. faithfulness or retrieval hit rate on your eval set]"; lesson: "[your lesson]".

**Follow-ups.** Why that embedding model or vector store? How did you choose chunk size? How do you handle hallucinations?

**What interviewers look for.** End-to-end understanding, reasons for choices, evaluation, and honest lessons.

---

### Q21. How would you convert a GenAI POC into a production-ready application?

**30-second answer.** A POC proves feasibility; production needs reliability, security, evaluation and operations. Define success metrics and acceptance criteria, harden data pipelines and access control, add guardrails and human review, build evaluation sets and regression gates in CI/CD, add observability for quality, latency and cost, control cost, plan rollback, and run a pilot before full rollout.

```mermaid
flowchart LR
    POC["POC:<br/>works on demo cases"] --> REQ["Production requirements:<br/>SLAs, security, cost,
acceptance metrics"]
    REQ --> DATA["Data hardening:<br/>pipelines, freshness,
access control, PII"]
    DATA --> SAFE["Guardrails + HITL<br/>for high-impact outputs"]
    SAFE --> EVAL["Eval sets + regression
gates in CI"]
    EVAL --> CICD["CI/CD: version prompts,<br/>indexes, models;
staged rollout"]
    CICD --> OBS["Observability:<br/>traces, quality, latency,
tokens, cost"]
    OBS --> PILOT["Pilot with real users"]
    PILOT --> PROD["Production + rollback plan"]
    OBS -.->|"regressions"| CICD
```

**Checklist.**

- [ ] Success metrics and acceptance thresholds agreed with the client.
- [ ] Data pipelines for ingestion, updates and deletion; document-level access control; PII handling.
- [ ] Guardrails for injection, unsafe output, grounding and format.
- [ ] Human review for high-impact outputs.
- [ ] Evaluation dataset with edge cases; automated evals in CI; release gates.
- [ ] Versioning of prompts, indexes, models and configurations.
- [ ] CI/CD with staged rollout (canary) and rollback.
- [ ] Observability: tracing, latency percentiles, error rates, token usage, cost, user feedback.
- [ ] Cost controls: caching, model routing, token limits, budgets and alerts.
- [ ] Security: authentication, authorization, secrets management, audit logs.
- [ ] Reliability: timeouts, retries, fallbacks, rate limits.
- [ ] Documentation, runbooks, ownership and support process.
- [ ] Pilot, feedback loop and gradual rollout.

**Industry example.** A retail client built a POC product-support assistant that answered demo questions well. For production, the team added permission-aware retrieval over current product documents, citation checks, an evaluation set from real support queries, tracing and cost dashboards, and a pilot with a small group of agents before rollout.

**Trade-offs.** Production hardening takes time and cost beyond the POC; skipping it risks unreliable answers, data exposure and uncontrolled cost.

**Follow-ups.** How do you define acceptance criteria for a GenAI system? How do you handle model upgrades? What does rollback mean for prompts and indexes?

**What interviewers look for.** The gap between POC and production, a concrete checklist, and operational ownership.

---

### Q22. How do you optimize LLM latency and token consumption?

**30-second answer.** Reduce the work per request and the tokens processed. Trim prompts and retrieved context, limit output length, use smaller or routed models for simple tasks, cache repeated prompts and answers, stream responses to reduce perceived latency, batch offline workloads, and use efficient serving techniques such as continuous batching and speculative decoding where the platform supports them. Measure time to first token, total latency percentiles, and tokens per request.

```mermaid
mindmap
  root((Latency and
token optimisation))
    Input tokens
      Trim system prompts
      Fewer / reranked chunks
      Summarise history
      Structured compact context
    Output tokens
      Max output limits
      Concise instructions
      Structured outputs
    Model choice
      Smaller models
      Routing by task difficulty
      Quantized models
    Caching
      Prompt / prefix caching
      Exact and semantic response cache
      Embedding cache
    Serving
      Streaming
      Continuous batching
      Speculative decoding
      Parallel tool calls
    Measurement
      Time to first token
      P95 / P99 latency
      Tokens and cost per request
```

**Depth.**

| Lever | Helps latency | Helps tokens/cost | Notes |
| --- | --- | --- | --- |
| Context trimming and reranking | Yes | Yes | Send only the most relevant chunks |
| Output length limits | Yes | Yes | Generation time grows with output tokens |
| Smaller / routed models | Yes | Yes | Keep larger models for hard requests |
| Prompt caching | Yes (repeated prefixes) | Often | Reuses computation for shared prefixes where supported |
| Response caching | Yes | Yes | Watch for stale answers and personalised content |
| Streaming | Perceived latency | No | Users see the first tokens sooner |
| Batching | Throughput | Can reduce cost per token | May add waiting time for single requests |
| Speculative decoding | Yes | No | A small draft model proposes tokens verified by the larger model |
| Structured outputs | Sometimes | Can | Shorter, predictable outputs; fewer retries |

**Industry example.** A telecom support chatbot uses a small model to classify intent, answers repeated FAQs from a cache, sends only the top reranked chunks to the LLM, streams replies, and caps output length for short procedural answers.

**Trade-offs.** Smaller models and shorter context reduce latency and cost but can reduce quality; caching helps repeated queries but risks stale or mismatched answers.

**Follow-ups.** Time to first token vs total latency? How does prompt caching work? When is speculative decoding useful?

**What interviewers look for.** Several concrete levers across tokens, models, caching and serving, and measurement.

Related: [JPMorgan R3-Q3](JPMORGAN-APPLIED-AI-ML-INTERVIEW.md#r3-q3-how-do-you-balance-model-performance-latency-and-infrastructure-costs).

---

### Q23. Explain your experience with cloud deployment and MLOps

**30-second answer.** Describe what you have actually deployed: packaging (containers), where it ran (cloud service, managed endpoint or self-hosted), how it was released (CI/CD, staged rollout), and how it was monitored. Be specific about your role and honest about the scale; if your experience is with local or containerised setups, say so and explain how the same practices map to cloud services.

**STAR template.**

- **Situation:** the application and deployment need.
- **Task:** your responsibility.
- **Action:** packaging, environment, CI/CD, monitoring, cost controls.
- **Result:** "[your measured result]".

**Worked example (adapt it): reproducible example projects.**

- **Situation:** learning projects needed to run the same way on any machine. (See [`examples/langsmith-rag-eval/`](../examples/langsmith-rag-eval/README.md) and [`examples/crewai-support-triage/`](../examples/crewai-support-triage/README.md).)
- **Task:** make each project reproducible and testable without API keys.
- **Action:** pinned dependencies with `pyproject.toml` and `uv.lock`, kept secrets in environment variables, added offline tests, and ran them from one test script.
- **Result:** "[your measured result]". For cloud deployment, describe "[your actual cloud platform and services, if any]".

**Depth: what to mention if you have used them.** Containers (Docker), managed model endpoints or Kubernetes, object storage for data and artefacts, CI/CD pipelines, secret managers, logging and monitoring services, autoscaling, and cost monitoring.

**Follow-ups.** How do you manage secrets? How do you roll back? How do you monitor cost?

**What interviewers look for.** Hands-on specifics, reproducibility, monitoring, and honesty about scope.

---

### Q24. How would you handle model failures and poor prediction accuracy?

**30-second answer.** First separate system failures (errors, timeouts, outages) from quality failures (wrong or inaccurate predictions). Reproduce and measure the problem, check data quality, drift and pipeline changes, compare against a baseline, and inspect errors by segment. Then fix the cause: repair data or pipelines, adjust thresholds, retrain or fine-tune, improve retrieval or prompts, add fallbacks and human review, and monitor to confirm recovery.

```mermaid
flowchart TD
    A["Alert: failures or
poor accuracy"] --> B{"System failure or
quality problem?"}
    B -->|"system: errors,<br/>timeouts, outage"| S1["Check logs, dependencies,<br/>provider status, resources"]
    S1 --> S2["Retry / fallback model /<br/>roll back deployment"]
    B -->|"quality: wrong or<br/>inaccurate outputs"| Q1["Reproduce and measure<br/>on a fixed eval set"]
    Q1 --> Q2{"Data issue?<br/>drift, leakage, labels,
pipeline change"}
    Q2 -->|"yes"| Q3["Fix data / pipeline,<br/>retrain if needed"]
    Q2 -->|"no"| Q4{"Model or retrieval<br/>issue?"}
    Q4 -->|"classic ML"| Q5["Error analysis by segment,<br/>features, threshold, retrain"]
    Q4 -->|"GenAI / RAG"| Q6["Check retrieval, chunking,<br/>prompts, grounding;
add guardrails"]
    Q3 --> V["Validate fix on eval set"]
    Q5 --> V
    Q6 --> V
    S2 --> M["Monitor and document<br/>root cause"]
    V --> M
```

**Depth.**

1. **Detect.** Alerts on error rates, latency, drift, quality metrics and user feedback.
2. **Triage.** System vs quality; scope (all users or a segment); recent changes (data, code, model, prompt, index).
3. **Diagnose.** Data validation, drift checks, error analysis by segment, retrieval inspection for RAG, comparison with previous versions.
4. **Mitigate.** Fallback model or rules, rollback, human review for affected outputs.
5. **Fix.** Data repair, retraining, threshold changes, retrieval or prompt improvements.
6. **Prevent.** Regression tests, monitoring, staged rollouts, incident reviews.

**Industry example.** A manufacturing defect classifier starts missing defects after a camera change alters image brightness. Input drift checks flag the change; the team confirms with labelled samples, updates preprocessing or retrains with new images, and adds monitoring for image statistics. For a RAG assistant giving wrong answers, checking retrieved chunks shows the index was not updated after a policy change.

**Trade-offs.** Quick mitigations such as fallbacks restore service but may reduce quality; full fixes take longer but address root causes.

**Follow-ups.** How do you tell data drift from concept drift? How do you debug hallucinations? How do you communicate incidents to clients?

**What interviewers look for.** A structured triage process, root-cause analysis, mitigation and prevention.

---

## Quick revision checklist

- [ ] Contrast supervised and unsupervised learning, with evaluation for each.
- [ ] Draw a Transformer block and write the attention formula.
- [ ] List BERT's limitations and mitigations.
- [ ] Contrast classification and regression.
- [ ] List feature engineering techniques and leakage risks.
- [ ] Diagnose overfitting vs underfitting and give remedies.
- [ ] Draw the end-to-end GenAI architecture.
- [ ] Walk through RAG stages, vector databases, chunking strategies, chunk size and reranking.
- [ ] Decide between RAG and fine-tuning; explain LoRA and QLoRA with parameter math.
- [ ] Evaluate RAG at retrieval and generation level.
- [ ] Explain deployment and monitoring for ML and GenAI.
- [ ] Code second largest, flatten and maximum with edge cases.
- [ ] Prepare a STAR walkthrough of your GenAI project and cloud/MLOps experience.
- [ ] Give the POC-to-production checklist, latency/token levers and failure triage flow.
