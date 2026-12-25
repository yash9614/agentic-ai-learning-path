# JPMorgan Chase Applied AI/ML Engineer — Interview Question Set

> Source: a publicly shared interview-experience post ("JPMorgan Chase Interview Experience, Role: Applied AI/ML Engineer") with three rounds and 19 questions. It is **not** an official JPMorgan Chase publication, so treat the questions as reported, not confirmed.
>
> How to use: each answer starts with a **30-second answer** you can say out loud, then goes deeper, with a financial-services example, trade-offs, likely follow-ups and what interviewers look for. Links point to the deeper guides and runnable examples in this repo.
>
> See also the [Wipro AI/ML interview set](WIPRO-AI-ML-INTERVIEW.md).

## Contents

- [Round 1 — Technical: ML & Deep Learning](#round-1--technical-ml--deep-learning)
  - [R1-Q1. Complete training process of a neural network](#r1-q1-explain-the-complete-training-process-of-a-neural-network)
  - [R1-Q2. Stochastic Gradient Descent](#r1-q2-how-does-stochastic-gradient-descent-optimize-model-parameters)
  - [R1-Q3. Backpropagation and loss functions](#r1-q3-explain-backpropagation-and-different-loss-functions)
  - [R1-Q4. BERT vs GPT](#r1-q4-bert-vs-gpt-what-are-the-architectural-differences)
  - [R1-Q5. Embeddings and similarity](#r1-q5-how-do-embeddings-work-and-how-would-you-compare-their-similarity)
  - [R1-Q6. RAG architecture and retrieval strategies](#r1-q6-explain-rag-architecture-and-retrieval-strategies)
  - [R1-Q7. Evaluating ML and LLM performance](#r1-q7-how-do-you-evaluate-ml-and-llm-model-performance)
- [Round 2 — Applied AI + System Design](#round-2--applied-ai--system-design)
  - [R2-Q1. Production agentic AI for financial services](#r2-q1-design-a-production-ready-agentic-ai-application-for-financial-services)
  - [R2-Q2. Graph RAG](#r2-q2-how-would-you-implement-graph-rag)
  - [R2-Q3. Agent memory and context management](#r2-q3-how-do-you-design-agent-memory-and-context-management)
  - [R2-Q4. MCP and A2A](#r2-q4-explain-mcp-and-a2a-communication-protocols)
  - [R2-Q5. Evaluation and guardrails for agents](#r2-q5-how-would-you-implement-evaluation-and-guardrails-for-ai-agents)
  - [R2-Q6. Data privacy and access control](#r2-q6-how-do-you-ensure-data-privacy-and-access-control-in-enterprise-ai)
  - [R2-Q7. MLOps deployment and monitoring](#r2-q7-how-would-you-deploy-and-monitor-ml-models-using-mlops)
- [Round 3 — Hiring Manager + Behavioral](#round-3--hiring-manager--behavioral)
  - [R3-Q1. A challenging AI project](#r3-q1-explain-a-challenging-ai-project-you-delivered)
  - [R3-Q2. Reliability and accuracy in financial AI](#r3-q2-how-would-you-ensure-reliability-and-accuracy-in-financial-ai-applications)
  - [R3-Q3. Performance vs latency vs cost](#r3-q3-how-do-you-balance-model-performance-latency-and-infrastructure-costs)
  - [R3-Q4. A difficult technical decision](#r3-q4-describe-a-situation-where-you-had-to-make-a-difficult-technical-decision)
  - [R3-Q5. Collaboration across teams](#r3-q5-how-do-you-collaborate-with-product-engineering-and-business-teams)

---

## Round 1 — Technical: ML & Deep Learning

### R1-Q1. Explain the complete training process of a Neural Network

**30-second answer.** Prepare and split the data, choose an architecture and loss, then repeat: forward pass to get predictions, compute the loss, backpropagate to get gradients, and update the weights with an optimizer. Do this in mini-batches over many epochs, watch validation metrics to tune hyperparameters and stop before overfitting, and finally evaluate once on a held-out test set before deployment and monitoring.

```mermaid
flowchart LR
    D["Data: collect, clean,<br/>split train / val / test"] --> P["Preprocess:<br/>scale, encode, tokenize"]
    P --> I["Initialise weights<br/>(e.g. He / Xavier)"]
    I --> F["Forward pass:<br/>layers + activations"]
    F --> L["Loss vs targets"]
    L --> B["Backward pass:<br/>gradients via backprop"]
    B --> U["Optimizer step:<br/>SGD / AdamW"]
    U -->|"next mini-batch"| F
    U -->|"end of epoch"| V{"Validation<br/>improved?"}
    V -->|"yes: save checkpoint"| F
    V -->|"no for N epochs:<br/>early stopping"| T["Test once on<br/>held-out set"]
    T --> M["Deploy + monitor drift"]
```

**Depth.**

1. **Data.** Define the target and the prediction time. In banking, build features only from information available at that time (point-in-time correctness) to avoid leakage. Split by time for time-dependent problems, and keep a test set untouched until the end.
2. **Preprocessing.** Scale numeric features (standardisation), encode categoricals, tokenise text. Fit scalers and encoders on the training split only.
3. **Architecture.** Input size, hidden layers, activations (ReLU and variants), output layer matched to the task (sigmoid for binary, softmax for multi-class, linear for regression).
4. **Initialisation.** Random, scaled initialisation (He for ReLU, Xavier/Glorot for tanh) breaks symmetry and keeps activations from exploding or vanishing.
5. **Forward pass.** For layer $l$: $z^{(l)} = W^{(l)} a^{(l-1)} + b^{(l)}$, $a^{(l)} = g(z^{(l)})$.
6. **Loss.** Compare predictions with targets (see [R1-Q3](#r1-q3-explain-backpropagation-and-different-loss-functions)).
7. **Backward pass.** Compute $\partial L / \partial W$ and $\partial L / \partial b$ for every layer with the chain rule.
8. **Update.** Optimizer step, often with weight decay, gradient clipping and learning-rate schedules.
9. **Regularisation.** Dropout, weight decay, early stopping, data augmentation; batch or layer normalisation for stable training.
10. **Model selection.** Tune hyperparameters on the validation set; pick the checkpoint with the best validation metric.
11. **Final evaluation and deployment.** Report test metrics once, then monitor in production for drift and degradation.

Minimal PyTorch training loop (syntax-checked; a runnable NumPy version with manual backpropagation is in [`examples/jpmc-interview-snippets/`](../examples/jpmc-interview-snippets/README.md)):

```python
import torch
from torch import nn

model = nn.Sequential(nn.Linear(n_features, 64), nn.ReLU(), nn.Dropout(0.2), nn.Linear(64, 1))
loss_fn = nn.BCEWithLogitsLoss(pos_weight=torch.tensor([neg / pos]))  # imbalanced fraud labels
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-2)

for epoch in range(max_epochs):
    model.train()
    for xb, yb in train_loader:          # mini-batches
        opt.zero_grad()
        loss = loss_fn(model(xb).squeeze(-1), yb)
        loss.backward()                  # backprop
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt.step()
    val_loss = evaluate(model, val_loader)
    # early stopping on val_loss, keep best checkpoint
```

**Financial-services example.** A card-fraud classifier: features such as amount, merchant category, time since last transaction and device change; labels are confirmed fraud, which are rare (often well under 1%). Use class weighting or focal loss, evaluate with precision-recall AUC rather than accuracy, and choose the decision threshold from the cost of missed fraud versus false declines.

**Trade-offs.** Bigger models fit better but overfit and cost more; more epochs help until validation loss rises; aggressive regularisation can underfit.

**Follow-ups.** Why split by time? What is data leakage? Why does batch normalisation help? How do you pick the threshold?

**What interviewers look for.** The full loop in order, awareness of leakage and class imbalance, and that model selection uses validation data while the test set is used once.

---

### R1-Q2. How does Stochastic Gradient Descent optimize model parameters?

**30-second answer.** Gradient descent moves parameters in the direction that decreases the loss fastest, opposite to the gradient. Batch gradient descent computes the gradient over all data, SGD over one example, and mini-batch SGD over a small batch, which is what deep learning uses. The update is $\theta \leftarrow \theta - \eta \nabla_\theta L$. Momentum and adaptive methods like Adam build on it.

$$
\theta_{t+1} = \theta_t - \eta \, \nabla_\theta L(\theta_t; \, \mathcal{B}_t)
$$

where $\eta$ is the learning rate and $\mathcal{B}_t$ is the mini-batch at step $t$.

**Depth.**

| Variant | Gradient computed on | Pros | Cons |
| --- | --- | --- | --- |
| Batch GD | Entire training set | Stable, exact gradient | Slow, memory-heavy, can stick in sharp minima |
| SGD | One example | Cheap steps, noise can help escape shallow minima | Noisy, poor hardware utilisation |
| Mini-batch SGD | Tens to thousands of examples | Vectorised on GPUs, good noise/stability balance | Batch size is another hyperparameter |

- **Learning rate.** Too high diverges or oscillates; too low is slow. Schedules (step decay, cosine decay, warmup) change it during training.
- **Momentum.** $v_t = \beta v_{t-1} + \nabla L$, $\theta \leftarrow \theta - \eta v_t$: accumulates consistent directions and damps oscillations.
- **Adam / AdamW.** Keep running averages of gradients and squared gradients, so each parameter gets its own effective step size. AdamW decouples weight decay from the gradient update and is the usual default for training transformers. SGD with momentum can still generalise well for some vision models.
- **Why noise helps.** Mini-batch noise makes the path less likely to settle in sharp minima, which often generalise worse.

**Financial-services example.** Training a credit-risk model on millions of loan records: full-batch gradients are impractical, so mini-batches are used. With rare defaults, stratified batches or class weights keep each batch informative.

**Trade-offs.** Larger batches give smoother gradients and better GPU use but may need a higher learning rate and can generalise slightly worse; adaptive optimizers converge fast but store extra state per parameter.

**Follow-ups.** SGD vs AdamW for transformers? What is gradient clipping? Why warmup? What happens with a learning rate that is too large?

**What interviewers look for.** The update equation, the three variants, learning-rate effects, and knowing that "SGD" in practice usually means mini-batch SGD, often with momentum.

---

### R1-Q3. Explain Backpropagation and different loss functions

**30-second answer.** Backpropagation computes the gradient of the loss with respect to every weight by applying the chain rule from the output back to the input, reusing intermediate results. It is reverse-mode automatic differentiation. The optimizer then uses those gradients to update the weights. The loss function defines what "wrong" means and must match the task: MSE or MAE for regression, binary or categorical cross-entropy for classification.

```mermaid
flowchart LR
    X["x"] --> M1(("× w"))
    W["w"] --> M1
    M1 --> A1(("+ b"))
    B["b"] --> A1
    A1 -->|"z"| S["σ(z)"]
    S -->|"ŷ"| L(("Loss L(ŷ, y)"))
    Y["y"] --> L
    L -.->|"∂L/∂ŷ"| S
    S -.->|"∂L/∂z = ∂L/∂ŷ · σ'(z)"| A1
    A1 -.->|"∂L/∂w = ∂L/∂z · x"| W
    A1 -.->|"∂L/∂b = ∂L/∂z"| B
```

Solid arrows are the forward pass; dashed arrows are gradients flowing backward.

**Depth.**

- The forward pass stores intermediate values. The backward pass computes local derivatives at each node and multiplies them along paths, summing where paths meet.
- For a layer, $\delta^{(l)} = (W^{(l+1)})^T \delta^{(l+1)} \odot g'(z^{(l)})$ and $\partial L / \partial W^{(l)} = \delta^{(l)} (a^{(l-1)})^T$.
- **Vanishing gradients.** Sigmoid and tanh saturate, so deep networks trained with them learn slowly in early layers; ReLU, residual connections and normalisation help.
- **Exploding gradients.** Common in recurrent networks; gradient clipping caps the norm.
- Frameworks such as PyTorch autograd build the graph during the forward pass and run backpropagation automatically.

| Loss | Formula | Use |
| --- | --- | --- |
| MSE | $\frac{1}{n}\sum (y_i - \hat y_i)^2$ | Regression; penalises large errors strongly |
| MAE | $\frac{1}{n}\sum \lvert y_i - \hat y_i \rvert$ | Regression with outliers |
| Huber | Quadratic near 0, linear far away | Robust regression |
| Binary cross-entropy | $-\frac{1}{n}\sum [y_i \log \hat p_i + (1-y_i)\log(1-\hat p_i)]$ | Binary classification |
| Categorical cross-entropy | $-\sum_k y_k \log \hat p_k$ | Multi-class classification |
| Focal loss | $-\alpha (1-\hat p)^\gamma \log \hat p$ | Very imbalanced classes |
| Contrastive / triplet | Pull similar pairs together, push others apart | Training embedding models |

For language models, next-token prediction is categorical cross-entropy over the vocabulary.

**Financial-services example.** An AML alert classifier: binary cross-entropy with a positive class weight, because missing a suspicious transaction costs more than reviewing an extra alert. For predicting loss-given-default amounts with occasional extreme values, Huber loss is more robust than MSE.

**Trade-offs.** MSE is smooth but sensitive to outliers; cross-entropy pairs naturally with sigmoid/softmax outputs and gives stronger gradients when the model is confidently wrong.

**Follow-ups.** Why not use MSE for classification? What causes vanishing gradients? What does `loss.backward()` actually compute?

**What interviewers look for.** The chain rule explained on a small graph, the difference between backpropagation (computing gradients) and gradient descent (using them), and matching losses to tasks.

---
### R1-Q4. BERT vs GPT: what are the architectural differences?

**30-second answer.** BERT is an encoder-only transformer trained with masked language modelling: it sees tokens on both sides, so it builds bidirectional representations good for understanding tasks like classification, named-entity recognition and embeddings. GPT is a decoder-only transformer trained with causal (next-token) language modelling: each token only attends to earlier tokens, so it generates text autoregressively. Most modern chat LLMs are decoder-only.

```mermaid
flowchart TB
    subgraph BERT["BERT: encoder-only"]
        B1["Input with [MASK] tokens"] --> B2["Token + position + segment embeddings"]
        B2 --> B3["Bidirectional self-attention<br/>(sees left and right)"]
        B3 --> B4["Predict masked tokens (MLM)"]
        B3 --> B5["Fine-tune heads:<br/>classification, NER, QA"]
    end
    subgraph GPT["GPT: decoder-only"]
        G1["Prompt tokens"] --> G2["Token + position embeddings"]
        G2 --> G3["Causal self-attention<br/>(only earlier tokens)"]
        G3 --> G4["Predict next token"]
        G4 -->|"append and repeat"| G3
    end
```

| | BERT | GPT |
| --- | --- | --- |
| Architecture | Transformer encoder stack | Transformer decoder stack (no cross-attention) |
| Attention | Bidirectional | Causal / unidirectional |
| Pretraining | Masked LM (plus next sentence prediction in the original BERT) | Next-token prediction |
| Strength | Understanding: classification, NER, retrieval encoders | Generation: chat, summarisation, code, reasoning |
| Output | Contextual embedding per token | Next-token distribution |
| Typical use in 2026 | Embedding models, rerankers, classifiers | LLM behind agents and RAG |

**Depth.** Both use multi-head self-attention, $\mathrm{Attention}(Q,K,V) = \mathrm{softmax}\!\left(\frac{QK^T}{\sqrt{d_k}}\right)V$; the key difference is the attention mask. Encoder-decoder models (T5, BART) combine both. BERT-style encoders are still widely used as embedding and cross-encoder reranker models, while instruction-tuned decoder-only LLMs dominate generation.

**Financial-services example.** Use a BERT-style or modern embedding model to embed regulatory documents for retrieval, a cross-encoder reranker to reorder candidates, and a decoder-only open-weight LLM (for example served on Groq) to draft the answer with citations.

**Trade-offs.** Bidirectional context helps understanding, but BERT is not naturally generative; causal models generate well but each position sees only left context.

**Follow-ups.** Why divide by $\sqrt{d_k}$? What is the difference between an embedding model and a reranker? Encoder-decoder vs decoder-only?

**What interviewers look for.** Encoder vs decoder, the attention mask, the pretraining objectives, and matching each architecture to tasks.

---

### R1-Q5. How do embeddings work, and how would you compare their similarity?

**30-second answer.** An embedding maps text (or images, users, transactions) to a dense vector so that similar meanings are close in vector space. Embedding models are trained so related items get similar vectors, often with contrastive learning. Compare vectors with cosine similarity, dot product or Euclidean distance; cosine similarity is the usual choice for text, and for L2-normalised vectors it equals the dot product.

$$
\cos(\mathbf{a}, \mathbf{b}) = \frac{\mathbf{a} \cdot \mathbf{b}}{\lVert \mathbf{a} \rVert \, \lVert \mathbf{b} \rVert}
$$

**Depth.**

- **Word vs sentence embeddings.** Word2Vec and GloVe give one vector per word; transformer encoders give contextual token vectors that are pooled into sentence or passage embeddings.
- **Training.** Contrastive objectives pull matching pairs (query, relevant passage) together and push negatives apart.
- **Similarity measures.**

| Measure | Notes |
| --- | --- |
| Cosine similarity | Angle only; ignores magnitude; range −1 to 1 |
| Dot product | Equals cosine if vectors are L2-normalised; otherwise favours larger magnitudes |
| Euclidean distance | Sensitive to magnitude; for normalised vectors, ranking is equivalent to cosine |

- **Search.** Vector databases use approximate nearest neighbour indexes (HNSW, IVF) with a distance metric; use the metric the embedding model was trained or recommended with.
- **Pitfalls.** Vectors from different models cannot be compared; similarity thresholds must be tuned per model and dataset; embeddings can encode bias.

```python
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("BAAI/bge-small-en-v1.5")   # open-weight, runs locally
texts = ["Customer disputes a card transaction",
         "Cardholder reports an unauthorised charge",
         "Quarterly revenue forecast"]
emb = model.encode(texts, normalize_embeddings=True)     # unit vectors
sim = emb @ emb.T                                        # dot product == cosine similarity
```

**Financial-services example.** Cluster customer complaints by embedding similarity to spot emerging issues, or match KYC documents to policy sections. For exact identifiers such as ISINs, account numbers or regulation article numbers, keyword search (BM25) often beats embeddings, which is one reason hybrid retrieval is common.

**Trade-offs.** Larger embedding models are often more accurate but slower and costlier to store; small local models are cheap and keep data in-house.

**Follow-ups.** Cosine vs dot product? How do you evaluate an embedding model (retrieval recall, benchmark suites)? How do you handle domain vocabulary?

**What interviewers look for.** The meaning of the vector space, the cosine formula, normalisation, and awareness that exact terms need keyword search.

Runnable NumPy version: [`examples/jpmc-interview-snippets/`](../examples/jpmc-interview-snippets/README.md). The sentence-transformers snippet above is syntax-checked only.

Deeper: [RAG Fundamentals, Embeddings & Chunking](../04-agentic-rag/RAG-FUNDAMENTALS-EMBEDDINGS-AND-CHUNKING.md).

---

### R1-Q6. Explain RAG architecture and retrieval strategies

**30-second answer.** Retrieval-augmented generation finds relevant documents at query time and puts them in the prompt so the LLM answers from that evidence rather than only from its parameters. Offline, documents are loaded, chunked, embedded and indexed. Online, the query is optionally rewritten, candidates are retrieved (dense, keyword or hybrid), reranked and passed to the LLM, which answers with citations. RAG reduces hallucinations, keeps knowledge current and allows access control per document.

```mermaid
flowchart LR
    subgraph OFF["Indexing (offline)"]
        D["Documents:<br/>policies, regulations"] --> C["Chunk + metadata<br/>(source, date, access tags)"]
        C --> E["Embed chunks"]
        E --> V[("Vector index")]
        C --> K[("Keyword index<br/>BM25")]
    end
    subgraph ON["Answering (online)"]
        Q["User question"] --> ACL["Access filter<br/>(user permissions)"]
        ACL --> RW["Query rewrite /<br/>multi-query"]
        RW --> V
        RW --> K
        V --> F["Hybrid fusion<br/>(e.g. RRF)"]
        K --> F
        F --> RR["Cross-encoder<br/>reranker"]
        RR --> P["Prompt: question +<br/>top chunks"]
        P --> LLM["LLM (open-weight,<br/>e.g. on Groq)"]
        LLM --> A["Answer + citations"]
        A --> CK["Citation / grounding check"]
    end
```

**Depth: retrieval strategies.**

| Strategy | Idea | Good for |
| --- | --- | --- |
| Dense retrieval | Embed query and chunks, nearest neighbours | Paraphrases, semantic matches |
| Sparse / keyword (BM25) | Term matching | IDs, codes, names, rare terms |
| Hybrid + fusion | Combine both, e.g. Reciprocal Rank Fusion | Most production systems |
| Metadata filtering | Filter by date, product, jurisdiction, permissions | Freshness and access control |
| Reranking | Cross-encoder scores query–chunk pairs | Precision of top results |
| Query transforms | Rewrite, expand, decompose, HyDE | Vague or multi-part questions |
| Parent-document / small-to-big | Retrieve small chunks, return larger context | Complete context |
| Self-querying | LLM extracts structured filters | Questions with explicit constraints |
| Corrective / adaptive RAG | Grade retrieved documents, retry or fall back | Robustness |
| Graph RAG | Retrieve over entities and relationships | Multi-hop questions ([R2-Q2](#r2-q2-how-would-you-implement-graph-rag)) |

**Financial-services example.** Regulatory report Q&A: an analyst asks "What are the reporting thresholds for suspicious transactions in jurisdiction X?" Hybrid retrieval catches both the concept and the exact regulation number; metadata filters restrict results to the analyst's jurisdiction and current document versions; the answer cites document and section, and refuses when evidence is missing.

**Trade-offs.** Hybrid retrieval and reranking improve quality but add latency and components; larger chunks give more context but dilute relevance; more retrieved chunks cost more tokens.

**Follow-ups.** How do you choose chunk size? How do you evaluate retrieval (recall@k, MRR, nDCG) and answers (faithfulness)? How do you keep the index fresh? How do you enforce document permissions?

**What interviewers look for.** Offline vs online stages, hybrid retrieval plus reranking, citations, access control and evaluation.

Deeper: [Production RAG: Hybrid, Rerank & Eval](../04-agentic-rag/PRODUCTION-RAG-HYBRID-RERANK-AND-EVAL.md), [Query Transforms & Retrieval Strategies](../04-agentic-rag/QUERY-TRANSFORMS-AND-RETRIEVAL-STRATEGIES.md), [Secure Enterprise RAG](../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md).

---

### R1-Q7. How do you evaluate ML and LLM model performance?

**30-second answer.** For classic ML, pick metrics that match the task and business cost: precision, recall, F1, ROC-AUC and PR-AUC for classification, MAE or RMSE for regression, plus calibration and fairness checks, measured on held-out and out-of-time data. For LLMs and RAG, evaluate each stage: retrieval metrics, answer quality (faithfulness, relevance, correctness) using reference-based metrics, LLM-as-judge and human review, plus safety, latency and cost, tracked across versions with tools like LangSmith.

**Depth.**

| Area | Metrics |
| --- | --- |
| Classification | Accuracy (only if balanced), precision, recall, F1, ROC-AUC, PR-AUC, confusion matrix |
| Probabilities | Calibration curve, Brier score, log loss |
| Regression | MAE, RMSE, MAPE, $R^2$ |
| Ranking / retrieval | recall@k, precision@k, MRR, nDCG |
| RAG answers | Faithfulness / groundedness, answer relevance, context precision and recall (RAGAS) |
| LLM generation | Task accuracy on a golden set, LLM-as-judge with a rubric, human review, pairwise preference |
| Agents | Task success, tool-call correctness, trajectory, number of steps, guardrail violations |
| Operations | P50 / P95 / P99 latency, tokens and cost per request, error rate |

- **Imbalanced data.** Accuracy misleads; use PR-AUC, recall at a fixed false-positive rate, and choose thresholds by cost.
- **LLM-as-judge.** Scales well but has biases (position, verbosity, self-preference); calibrate it against human labels and use a clear rubric.
- **Regression testing.** Keep a fixed evaluation set and compare versions as experiments before release.

**Financial-services example.** For a fraud model, report recall at a fixed review capacity (for example within the top-scored transactions analysts can review) and monitor calibration. For a support agent answering policy questions, measure retrieval recall, faithfulness to the cited policy, correct refusals on out-of-scope questions, and escalation accuracy.

**Trade-offs.** Automatic metrics are cheap but approximate; human review is accurate but slow; LLM judges scale but need validation.

**Follow-ups.** ROC-AUC vs PR-AUC? How do you evaluate an agent trajectory? How do you detect judge bias?

**What interviewers look for.** Metrics matched to business cost, separate retrieval and generation evaluation, and evaluation treated as an ongoing process.

Deeper: [RAGAS Evaluation (runnable)](../04-agentic-rag/RAGAS-EVALUATION-RUNNABLE.md), [LangSmith RAG eval demo](../examples/langsmith-rag-eval/README.md), [LLM Observability, Tracing & Monitoring](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

---
## Round 2 — Applied AI + System Design

### R2-Q1. Design a production-ready Agentic AI application for financial services

**30-second answer.** Start from the use case and its risk level, for example a customer-support or KYC document-review assistant. Put an API gateway with authentication in front, redact PII, and run an orchestrated agent (for example LangGraph) that retrieves from permission-filtered knowledge, calls approved tools through MCP, and pauses for human approval before high-risk actions. Surround it with guardrails on input, tool calls and output, full audit logging and tracing, offline and online evaluation, and model-risk review before release. Design for failure: timeouts, fallbacks, escalation to humans and rollback.

```mermaid
flowchart TB
    U["Customer / analyst"] --> GW["API gateway:<br/>authN, rate limits"]
    GW --> PII["PII detection +<br/>redaction / tokenisation"]
    PII --> IG["Input guardrails:<br/>injection, policy, scope"]
    IG --> ORCH["Agent orchestrator<br/>(LangGraph state machine)"]
    ORCH --> MEM[("Session state +<br/>long-term memory")]
    ORCH --> RET["Permission-filtered<br/>hybrid retrieval + rerank"]
    RET --> KB[("Policies, product docs,<br/>regulations")]
    ORCH --> MCP["MCP tool servers"]
    MCP --> CORE[("Core banking, CRM,<br/>case management")]
    ORCH --> LLM["Model gateway:<br/>routing, fallback, quotas"]
    LLM --> M1["Open-weight LLM<br/>(Groq / self-hosted HF)"]
    ORCH --> RISK{"High-risk action?<br/>(refund, account change,
SAR draft)"}
    RISK -->|"yes"| HITL["Human approval queue"]
    RISK -->|"no"| OG["Output guardrails:<br/>grounding, PII leak, tone"]
    HITL -->|"approved"| OG
    HITL -->|"rejected"| ESC["Escalate / explain"]
    OG --> U
    ORCH -.-> OBS[("Traces, audit log,<br/>eval + drift dashboards")]
    HITL -.-> OBS
    OG -.-> OBS
```

**1. Requirements.**

- Functional: answer customer or analyst questions from approved sources, look up account or case data through tools, draft actions, escalate to humans.
- Non-functional: latency target (for chat, a few seconds to first token), availability, cost per conversation, data residency, auditability.
- Risk classification: read-only Q&A is lower risk; anything that moves money, changes accounts or feeds regulatory filings is high risk and needs approval.

**2. Components and data flow.**

1. The gateway authenticates the user (SSO / OAuth 2.0) and applies rate limits.
2. PII detection masks or tokenises sensitive fields before prompts leave the trusted boundary.
3. Input guardrails reject prompt injection, out-of-scope or disallowed requests.
4. The orchestrator keeps explicit state (LangGraph graph with checkpoints), decides the next step, and calls retrieval or tools.
5. Retrieval applies the user's permissions **before** ranking, so unauthorised documents never reach the prompt.
6. Tools are exposed through MCP servers with narrow scopes; write actions are separated from read actions.
7. The model gateway routes to models, applies quotas and falls back to another model on failure.
8. High-risk actions pause for human approval; the approval and the approver are recorded.
9. Output guardrails check grounding against retrieved sources, PII leakage and policy compliance.
10. Every step is traced and written to an append-only audit log.

**3. Security.** PII redaction, RBAC for roles and ABAC for attributes such as region, desk or client segment, least-privilege tool credentials, secrets in a vault, encryption in transit and at rest, data residency controls (keep data and inference in approved regions), and prompt-injection defences for content returned by tools and documents.

**4. Human-in-the-loop.** Use interrupts/checkpoints so the agent can pause, persist state and resume after a reviewer decides, possibly hours later. See [Production Approvals & Deterministic Business Rules](../06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md) and [HITL, State, Time Travel & Streaming](../05-human-in-the-loop/HITL-STATE-TIME-TRAVEL-AND-STREAMING.md).

**5. Evaluation.** Golden datasets per intent, retrieval and faithfulness metrics, agent trajectory checks, red-team tests for injection and data leakage, and regression runs in CI before each release. See [R2-Q5](#r2-q5-how-would-you-implement-evaluation-and-guardrails-for-ai-agents).

**6. Observability.** Traces per request (LangSmith or OpenTelemetry), token usage and cost per conversation, latency percentiles, tool error rates, escalation rate, guardrail triggers, and user feedback.

**7. Cost and latency.** Route simple intents to small models, cache frequent answers and embeddings, limit retrieved chunks and agent steps, stream responses, and set per-request step and token budgets.

**8. Failure modes.**

| Failure | Mitigation |
| --- | --- |
| Hallucinated policy | Answer only from retrieved sources, cite, refuse when evidence is weak |
| Prompt injection via documents or tool output | Treat retrieved content as data, restrict tools, check outputs |
| Tool outage | Timeouts, retries with backoff, fallback, hand off to a human |
| Runaway agent loop | Step limits, budgets, loop detection |
| Unauthorised data exposure | Permission filters at retrieval, output PII checks, audit |
| Model provider degradation | Model gateway with fallback, canary releases |

**9. Model risk management.** Banks commonly follow model risk management practices such as those described in the US Federal Reserve / OCC supervisory guidance SR 11-7: inventory of models, independent validation, ongoing monitoring, documentation and governance. Generative and agentic systems are often brought under similar governance, but expectations vary by regulator and firm, so say "aligned with" rather than claiming a specific rule requires it. Practical implications: document intended use and limitations, validate before release and periodically, keep audit trails of inputs, retrieved evidence, outputs and approvals, and provide explanations such as citations and decision reasons.

**Financial-services example.** A KYC document-review assistant: it extracts fields from onboarding documents, retrieves the KYC policy, flags mismatches, and drafts a review summary. It never approves a customer by itself; a KYC analyst approves or rejects, and the decision, evidence and model version are logged.

**Trade-offs.** More guardrails and human review increase safety but add latency and cost; multi-agent designs add flexibility but make debugging harder; self-hosting open-weight models helps with data residency but needs infrastructure.

**Follow-ups.** How do you version prompts and indexes? How do you roll back? How do you test injection resistance? How do you handle multi-region data?

**What interviewers look for.** Requirements and risk tiers first, security and access control designed in, human approval for high-risk actions, evaluation and monitoring, and honest handling of regulation.

---

### R2-Q2. How would you implement Graph RAG?

**30-second answer.** Graph RAG builds a knowledge graph of entities and relationships from documents, often with an LLM extracting them, and groups related entities into communities with summaries. At query time it either traverses from entities mentioned in the question (local search) or uses community summaries to answer broad questions (global search), and combines graph results with vector retrieval. It helps with multi-hop questions and questions about a whole corpus that plain chunk retrieval handles poorly.

```mermaid
flowchart TB
    subgraph IDX["Indexing"]
        D["Documents"] --> CH["Chunk"]
        CH --> EX["LLM extracts entities,<br/>relationships, claims"]
        EX --> G[("Knowledge graph<br/>e.g. Neo4j")]
        G --> CM["Community detection"]
        CM --> CS["Community summaries"]
        CH --> VE[("Vector index<br/>of chunks")]
    end
    subgraph QRY["Query"]
        Q["Question"] --> RT{"Question type"}
        RT -->|"specific entities"| LS["Local search:<br/>find entities, traverse<br/>neighbours + source chunks"]
        RT -->|"broad / corpus-level"| GS["Global search:<br/>map over community<br/>summaries, then reduce"]
        LS --> CTX["Combined context<br/>(+ vector results)"]
        GS --> CTX
        VE --> CTX
        CTX --> LLM["LLM answer<br/>with citations"]
    end
    G --> LS
    CS --> GS
```

**Depth.**

1. **Schema.** Define entity types (customer, account, company, beneficial owner, regulation) and relationships (owns, controls, transfers_to, cites).
2. **Extraction.** LLM extraction with a constrained schema, or existing structured data loaded directly; resolve duplicate entities.
3. **Storage.** A graph database such as Neo4j, queried with Cypher; store provenance (source document and chunk) on nodes and edges.
4. **Communities.** Cluster the graph and summarise each community so global questions can be answered from summaries.
5. **Retrieval.** Local search for entity-centric questions, global search for themes, hybrid with vector search for text evidence.
6. **Access control.** Apply permissions to nodes, edges and source documents.
7. **Evaluation.** Compare against vector RAG on multi-hop questions; check citation correctness.

**Financial-services example.** AML investigations: "Which accounts are connected to company X through shared directors or addresses within two hops?" A graph answers this by traversal; the LLM then explains the path using the source documents. Trade surveillance can similarly link related parties.

**Trade-offs.** Graph construction costs LLM calls and needs entity resolution; graphs can become stale; for simple fact lookup, vector or hybrid RAG is cheaper and sufficient.

**Follow-ups.** When is Graph RAG not worth it? How do you keep the graph in sync? How do you evaluate multi-hop answers?

**What interviewers look for.** Indexing vs query flow, local vs global search, provenance, and a clear use case where relationships matter.

Deeper: [Vectorless RAG, CAG & GraphRAG](../04-agentic-rag/VECTORLESS-CAG-AND-GRAPHRAG.md).

---

### R2-Q3. How do you design agent memory and context management?

**30-second answer.** Separate memory by lifetime. Working memory is the current context window: system prompt, recent messages, tool results. Short-term memory is the conversation or session state, persisted with checkpoints keyed by thread. Long-term memory stores user facts and preferences across sessions, and episodic memory stores past cases and outcomes the agent can recall. Manage context by trimming, summarising old turns, retrieving only relevant memories, and keeping sensitive data out or masked.

```mermaid
flowchart LR
    subgraph W["Working memory (context window)"]
        SP["System prompt + policies"]
        RT["Recent turns"]
        TR["Tool results + retrieved docs"]
    end
    ST[("Short-term memory:<br/>session state / checkpoints<br/>keyed by thread_id")] <--> W
    LT[("Long-term memory:<br/>user profile, preferences,<br/>stable facts")] -->|"retrieve relevant facts"| W
    EP[("Episodic memory:<br/>past cases, resolutions,<br/>lessons")] -->|"retrieve similar cases"| W
    W -->|"extract + write<br/>(with consent, PII rules)"| LT
    W -->|"store case outcome"| EP
    W --> SUM["Summarise / trim<br/>when near token limit"]
    SUM --> W
```

**Depth.**

| Tier | Scope | Storage | Example |
| --- | --- | --- | --- |
| Working | Current model call | Context window | Prompt, last turns, tool outputs |
| Short-term | One session / thread | Checkpointer (SQLite, Postgres) | Conversation state in LangGraph |
| Long-term | Across sessions, per user | Store / database / memory library (e.g. mem0) | Preferred language, verified contact channel |
| Episodic | Past tasks | Database + vector or keyword index | How a similar dispute was resolved |

- **Context budget.** Reserve space for instructions, retrieved evidence and the answer; summarise or drop old turns; compress large tool outputs.
- **Write policy.** Decide what is worth remembering, who can write it, and expiry (retention periods).
- **Isolation.** Key memory by user and tenant; never leak one customer's memory into another's session.
- **Privacy.** Store the minimum, mask PII, honour deletion requests.
- **Poisoning.** Memory written from untrusted content can carry injected instructions; validate before storing.

**Financial-services example.** A customer-support agent remembers within the session which transactions the customer asked about (short-term), recalls the customer's preferred language (long-term), and retrieves similar resolved disputes to suggest next steps (episodic), all scoped to that customer.

**Trade-offs.** Larger context windows reduce the need for summarisation but cost more and can dilute attention; long-term memory improves personalisation but adds privacy and correctness risks.

**Follow-ups.** How do you decide what to store? How do you handle conflicting memories? How do you delete a user's memory?

**What interviewers look for.** Clear tiers, persistence keyed by thread, context budgeting, isolation and privacy.

Deeper: [Memory, Voice & Data Agents](../06-workflows-and-routing/MEMORY-VOICE-DATA-AGENTS.md), [Conversation Memory & State Schemas](../02-langgraph-basics/CONVERSATION-MEMORY-AND-STATE-SCHEMAS.md).

---
### R2-Q4. Explain MCP and A2A communication protocols

**30-second answer.** MCP (Model Context Protocol) connects an AI application to tools, data and prompt templates through a standard client–server protocol, usually JSON-RPC; the host's model decides which tools to call. A2A (Agent2Agent) connects autonomous agents to each other: a client discovers a remote agent through its Agent Card and sends tasks that the remote agent works on with its own model. In short, MCP is agent-to-tool, A2A is agent-to-agent, and they are complementary.

```mermaid
sequenceDiagram
    participant H as Host app + LLM (MCP client)
    participant S as MCP server (accounts tool)
    participant C as Agent A (A2A client)
    participant R as Agent B (A2A server)
    H->>S: initialize / capability negotiation
    S-->>H: supported capabilities
    H->>S: tools/list
    S-->>H: tool names, descriptions, input schemas
    H->>S: tools/call get_transactions(account)
    S-->>H: tool result (data)
    Note over H: host's model reasons over the result
    C->>R: GET /.well-known/agent-card.json
    R-->>C: Agent Card (skills, URL, auth)
    C->>R: SendMessage (task)
    R-->>C: Task SUBMITTED -> WORKING
    Note over R: remote agent runs its own model + tools
    R-->>C: artifact + COMPLETED
```

| | MCP | A2A |
| --- | --- | --- |
| Connects | Agent / host to tools, resources, prompts | Agent to agent |
| Who reasons | The caller's model | The remote agent, with its own model |
| Discovery | Server capabilities and `tools/list`, `resources/list`, `prompts/list` | Public Agent Card |
| Primitives | Tools (model-controlled), resources (application-controlled), prompts (user-controlled) | Tasks, messages, artifacts |
| Transport | stdio (local subprocess) or Streamable HTTP | HTTP (JSON-RPC), streaming and push notifications |
| State | Tool calls are request/response | Task lifecycle: `SUBMITTED`, `WORKING`, `INPUT_REQUIRED`, `AUTH_REQUIRED`, `COMPLETED`, `FAILED`, `CANCELED`, `REJECTED` |
| Security | OAuth 2.1 for HTTP servers; local stdio relies on process isolation | Authentication of callers, per-skill authorization |

**Depth.**

- MCP servers can be local (stdio) or remote (HTTP). Sampling, roots and elicitation are client features; the 2026-07-28 spec revision deprecated sampling and roots, so check which protocol version an SDK implements.
- A2A tasks can be long-running; `INPUT_REQUIRED` asks the caller for more information and `AUTH_REQUIRED` asks for more credentials. `REJECTED` is a deliberate refusal, `FAILED` is an error.
- Security: validate tool descriptions and outputs (tool poisoning and injection), scope credentials per tool, authenticate A2A callers and authorize per skill rather than by message text.

**Financial-services example.** A support agent uses MCP servers for "get transactions" and "search policy". For a complex dispute it delegates to a separate disputes agent owned by another team through A2A; that agent runs its own workflow and returns a result artifact, while the support agent stays responsible for the customer conversation.

**Trade-offs.** MCP is simple and keeps reasoning in one place; A2A adds an extra model hop, cost and harder debugging, and pays off mainly across teams, vendors or frameworks.

**Follow-ups.** Tools vs resources vs prompts? stdio vs HTTP? How do you secure MCP servers? When would you use A2A instead of a tool?

**What interviewers look for.** The agent-to-tool vs agent-to-agent distinction, primitives, task states, and security.

Deeper: [A2A & MCP Interoperability](../07-mcp-integration/A2A-AND-MCP-INTEROPERABILITY.md), [MCP Resources, Subscriptions & A2A Security](../07-mcp-integration/MCP-RESOURCES-SUBSCRIPTIONS-AND-A2A-SECURITY.md), runnable [MCP example](../examples/course-mcp-project/README.md), [A2A example](../examples/course-a2a-project/README.md) and [A2A auth example](../examples/course-a2a-auth-project/README.md).

---

### R2-Q5. How would you implement evaluation and guardrails for AI agents?

**30-second answer.** Guardrails are runtime controls: validate and filter inputs (injection, PII, scope), restrict and validate tool calls (allow-lists, argument schemas, permissions), and check outputs (grounding, PII leakage, policy, format), with human approval for high-risk actions. Evaluation measures quality offline before release and online after: golden datasets, retrieval and faithfulness metrics, trajectory and tool-call checks, safety red-teaming, and production monitoring of traces, feedback and drift. Guardrails prevent bad behaviour; evaluation tells you whether the system is good enough.

```mermaid
flowchart TB
    subgraph RUN["Runtime guardrails"]
        I["User input"] --> G1["Input guardrails:<br/>injection detection, PII masking,<br/>scope / topic policy"]
        G1 --> AG["Agent reasoning"]
        AG --> G2["Tool guardrails:<br/>allow-list, schema validation,<br/>permissions, rate limits"]
        G2 --> TL["Tools / retrieval"]
        TL --> AG
        AG --> G3{"High-risk action?"}
        G3 -->|"yes"| HR["Human approval"]
        G3 -->|"no"| G4["Output guardrails:<br/>grounding / citations, PII leak,<br/>format, toxicity"]
        HR --> G4
        G4 --> O["Response"]
    end
    subgraph EVAL["Evaluation layers"]
        E1["Component: retrieval<br/>recall@k, MRR"]
        E2["Answer: faithfulness,<br/>relevance, correctness"]
        E3["Trajectory: tool choice,<br/>arguments, steps"]
        E4["Safety: red-team,<br/>injection, leakage"]
        E5["Online: traces, feedback,<br/>escalations, drift"]
    end
    RUN -.->|"traces + logs"| E5
    E1 --> GATE{"Release gate<br/>in CI"}
    E2 --> GATE
    E3 --> GATE
    E4 --> GATE
```

**Depth.**

- **Deterministic first.** Regex and schema checks, allow-lists and business rules are fast and predictable; model-based classifiers add coverage for fuzzy cases but can be wrong and cost latency.
- **Tool safety.** Validate arguments with Pydantic, enforce permissions inside the tool, make write actions idempotent, require approval for irreversible actions.
- **Evaluation datasets.** Build from real (anonymised) or synthetic cases, include edge cases and adversarial prompts, version them.
- **Agent-specific metrics.** Task success, correct tool selection and arguments, number of steps, unnecessary tool calls, escalation correctness.
- **Release gates.** Fail CI if key metrics drop below thresholds compared with the previous version.
- **Online.** Sample production traces for review, track thumbs up/down, escalation and guardrail trigger rates.

```python
import re

PROMISE = re.compile(r"refund (has been|is|was) (approved|issued)", re.I)

def check_reply(reply: str, cited_sources: list[str]) -> tuple[bool, str]:
    """Output guardrail for a support agent: no refund promises, must cite a source."""
    if PROMISE.search(reply):
        return False, "Reply promises a refund; refunds need human approval."
    if not cited_sources:
        return False, "Reply has no cited policy source."
    return True, "ok"
```

**Financial-services example.** A trade-surveillance assistant drafts case summaries. Guardrails block it from closing cases or contacting traders, require citations to trade records and policies, and mask personal data in outputs. Evaluation checks summary faithfulness against case files and measures how often analysts accept drafts without edits.

**Trade-offs.** Strict guardrails reduce risk but can block legitimate requests (false positives) and add latency; model-based guardrails are flexible but add cost and their own errors.

**Follow-ups.** How do you evaluate guardrails themselves? How do you handle a guardrail that fails? How do you test prompt injection?

**What interviewers look for.** Layered guardrails, deterministic checks, human approval, offline plus online evaluation, and release gates.

Deeper: [Guardrails, LLM Gateway & Bootcamp Apps](../06-workflows-and-routing/GUARDRAILS-LLM-GATEWAY-AND-BOOTCAMP-APPS.md), [Agent Security & Reliability](../06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md), [LangSmith RAG eval demo](../examples/langsmith-rag-eval/README.md).

---

### R2-Q6. How do you ensure data privacy and access control in enterprise AI?

**30-second answer.** Apply least privilege end to end. Authenticate users and services, authorize every data access with RBAC and ABAC, and filter retrieval by the user's permissions before documents reach the model. Minimise and redact PII in prompts, logs and traces, encrypt data in transit and at rest, keep data in approved regions, control which model providers receive data, and keep audit logs. Treat model outputs as a possible leak path and check them too.

```mermaid
flowchart LR
    U["User"] --> IDP["Identity provider<br/>(SSO, OAuth 2.0)"]
    IDP --> AUTHZ["Authorization:<br/>RBAC roles + ABAC attributes<br/>(region, desk, client segment)"]
    AUTHZ --> RED["PII detection +<br/>redaction / tokenisation"]
    RED --> RET["Retrieval with permission<br/>filter in the query"]
    RET --> DOCS[("Documents with<br/>access tags")]
    RET --> MG["Model gateway:<br/>approved providers / regions"]
    MG --> OUT["Output PII + policy check"]
    OUT --> U
    AUTHZ -.-> AUD[("Audit log:<br/>who, what, when, evidence")]
    RET -.-> AUD
    OUT -.-> AUD
```

**Depth.**

| Control | Practice |
| --- | --- |
| Authentication | SSO, OAuth 2.0 / OIDC for users; service identities and short-lived credentials for agents |
| Authorization | RBAC for job roles, ABAC for attributes like region or desk; enforce in tools and retrieval, not only in the UI |
| Retrieval filtering | Store access tags as metadata and filter inside the search query (pre-retrieval filtering) |
| PII | Detect and mask before prompts, logs and traces; re-identify only where needed |
| Data residency | Keep storage and inference in approved regions; choose self-hosted open-weight models where required |
| Provider controls | Contracts on data retention and training use; private endpoints |
| Logging | Audit who accessed what, which documents were retrieved, what the model answered |
| Retention and deletion | Retention periods, deletion workflows for personal data |
| Threats | Prompt injection that tries to exfiltrate data, over-privileged tools, leakage through outputs |

Regulations such as GDPR and sector rules may apply depending on jurisdiction and data; describe controls rather than claiming compliance.

**Financial-services example.** An internal research assistant: an analyst in one region can retrieve only research and client documents permitted for that region and desk. Client names are tokenised before the prompt, the model runs in an approved environment, and every retrieval is logged for audit.

**Trade-offs.** Strong filtering and redaction reduce leakage risk but can remove context the model needs; self-hosting gives control but costs infrastructure.

**Follow-ups.** Pre-filtering vs post-filtering in retrieval? How do you test for data leakage? How do you handle PII in traces sent to observability tools?

**What interviewers look for.** Least privilege, permission-aware retrieval, PII handling across prompts and logs, residency, and auditability.

Deeper: [Secure Enterprise RAG Architecture](../04-agentic-rag/SECURE-ENTERPRISE-RAG-ARCHITECTURE.md), [Agent Security & Reliability](../06-workflows-and-routing/AGENT-SECURITY-AND-RELIABILITY.md), [A2A auth example](../examples/course-a2a-auth-project/README.md).

---

### R2-Q7. How would you deploy and monitor ML models using MLOps?

**30-second answer.** MLOps applies CI/CD and operations practices to models: version data, code and models, train reproducibly in pipelines, validate and register models, deploy through staged rollouts (shadow, canary, blue-green), and monitor service health, data and prediction drift, and model quality. When drift or degradation crosses thresholds, alert, investigate and retrain or roll back. For LLM applications, add prompt and index versions, evaluation runs, tracing, and cost and latency monitoring.

```mermaid
flowchart LR
    DC["Data + code +<br/>config versions"] --> TR["Training pipeline<br/>(reproducible)"]
    TR --> EV["Validation:<br/>metrics, bias, robustness"]
    EV --> REG[("Model registry<br/>+ approval")]
    REG --> SH["Shadow / canary<br/>deployment"]
    SH --> PR["Production serving<br/>(batch or online)"]
    PR --> MON["Monitoring:<br/>latency, errors, data drift,<br/>prediction drift, quality"]
    MON --> DEC{"Drift or quality<br/>drop?"}
    DEC -->|"no"| PR
    DEC -->|"yes"| RT["Alert, investigate,<br/>retrain or roll back"]
    RT --> TR
```

**Depth.**

- **Versioning.** Data snapshots, feature definitions, code, hyperparameters, model artifacts and, for LLMs, prompts and retrieval indexes.
- **CI/CD.** Tests for data schemas, training code and model quality; model validation and approval before promotion.
- **Deployment patterns.** Batch scoring, online APIs, streaming; shadow (copy traffic, no effect), canary (small share of traffic), blue-green (switch between two environments).
- **Monitoring.** Latency, throughput, errors; input drift; prediction drift; ground-truth quality when labels arrive (often delayed in fraud and credit).
- **Drift metric.** Population Stability Index compares a feature's distribution between a reference and current window:

$$
\mathrm{PSI} = \sum_{i=1}^{B} (a_i - e_i) \, \ln\!\left(\frac{a_i}{e_i}\right)
$$

where $e_i$ and $a_i$ are the reference and current proportions in bin $i$. Common rules of thumb: below 0.1 little change, 0.1–0.25 moderate, above 0.25 significant; confirm with business context.

```python
import numpy as np

def psi(expected, actual, bins=10, eps=1e-6):
    edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(actual, edges)[0] / len(actual)
    e, a = np.clip(e, eps, None), np.clip(a, eps, None)
    return float(np.sum((a - e) * np.log(a / e)))
```

**Financial-services example.** A credit-risk model is retrained on a schedule and on drift alerts. A new version is scored in shadow alongside the current model, then promoted after validation. Monitoring tracks score distribution shifts, calibration and, once outcomes arrive, default rates by score band; model changes go through model risk review.

**Trade-offs.** Frequent retraining tracks change but increases validation workload; canary releases reduce risk but slow rollout; delayed labels mean drift metrics act as early warnings, not proof of quality loss.

**Follow-ups.** Data drift vs concept drift? How do you monitor without labels? How do you roll back a model? What changes for LLM apps?

**What interviewers look for.** The full loop from versioning to monitoring and retraining, rollout strategies, drift metrics, and governance.

Deeper: [LLM Observability, Tracing & Monitoring](../06-workflows-and-routing/LLM-OBSERVABILITY-TRACING-AND-MONITORING.md).

---
## Round 3 — Hiring Manager + Behavioral

Behavioral answers work best in **STAR** form: **S**ituation, **T**ask, **A**ction, **R**esult. The worked examples below are **example stories to adapt**, built around projects in this repo. Replace the bracketed placeholders with your own facts and measured results; do not present example numbers as real.

### R3-Q1. Explain a challenging AI project you delivered

**30-second answer.** Pick one project, state the business problem and why it was hard, explain your role and the key technical decisions, and end with the outcome and what you learned. For financial services, mention reliability, evaluation and risk controls, not only model quality.

**STAR template.**

- **Situation:** the business problem, users, constraints (data, latency, compliance).
- **Task:** what you were responsible for and the success criteria.
- **Action:** architecture, key decisions, how you handled the hardest part, how you evaluated.
- **Result:** measured outcome "[your measured result]", what changed for users, lessons.

**Worked example (adapt it): support-triage agent.**

- **Situation:** support tickets needed routing and first replies; refund requests were sensitive and could not be auto-approved. (This repo's [support-triage spec](PROJECT-1-SUPPORT-TRIAGE-SPEC.md) and [CrewAI support-triage demo](../examples/crewai-support-triage/README.md) are good material.)
- **Task:** build a triage flow that classifies tickets, drafts replies, routes refunds to a human reviewer, and can be evaluated offline.
- **Action:** used structured outputs and a guardrail that rejects replies promising refunds, with limited retries; persisted flow state so reviews could resume; added tracing and an evaluation run on synthetic data; compared a CrewAI Flow with a LangGraph version for control and debuggability.
- **Result:** "[your measured result, e.g. routing accuracy or reviewer acceptance on your eval set]"; learned "[your lesson, e.g. deterministic checks catch unsafe replies better than prompt instructions alone]".

**Follow-ups.** What would you do differently? How did you measure success? What failed first?

**What interviewers look for.** Ownership, concrete decisions, evaluation, and honest lessons.

---

### R3-Q2. How would you ensure reliability and accuracy in financial AI applications?

**30-second answer.** Ground answers in approved sources with citations, use deterministic rules for decisions that must be exact, validate structured outputs, add guardrails and human approval for high-risk actions, and evaluate continuously on representative and adversarial cases. Engineer for reliability with timeouts, retries, fallbacks, idempotent actions, monitoring and rollback, and keep audit trails for review.

**Depth.**

| Goal | Techniques |
| --- | --- |
| Accuracy | RAG with hybrid retrieval and reranking, citations, structured outputs with schema validation, low temperature for factual tasks, calculations done in code rather than by the LLM |
| Reliability | Timeouts, retries with backoff, fallback models, circuit breakers, idempotency keys for actions, step limits |
| Safety | Input/output guardrails, permission-aware retrieval, human approval for money movement or account changes |
| Assurance | Offline eval sets, regression gates, red-teaming, production monitoring, incident review |
| Governance | Model documentation, validation, audit logs of inputs, evidence, outputs and approvals |

**Financial-services example.** A regulatory report Q&A assistant answers only from the current approved regulation versions, cites section numbers, refuses when evidence is insufficient, and routes uncertain cases to a compliance analyst. Numeric figures are computed by code from source data, not generated by the LLM.

**Trade-offs.** More checks increase accuracy and safety but add latency and may increase refusals; human review improves reliability but limits throughput.

**Follow-ups.** How do you measure hallucination rate? How do you handle conflicting sources? What is your escalation policy?

**What interviewers look for.** Grounding, deterministic computation, layered controls, monitoring and auditability.

Deeper: [Production Approvals & Deterministic Business Rules](../06-workflows-and-routing/PRODUCTION-APPROVALS-AND-DETERMINISTIC-BUSINESS-RULES.md).

---

### R3-Q3. How do you balance model performance, latency, and infrastructure costs?

**30-second answer.** Start from the product requirement: the quality bar and latency budget for each use case. Then choose the smallest model and simplest pipeline that meet them, measure quality, P95/P99 latency and cost per request on an evaluation set, and optimise with routing, caching, batching, retrieval limits and streaming. Revisit as usage grows.

```mermaid
flowchart TD
    S["Define quality bar +<br/>latency budget + cost target"] --> B{"Simple, high-volume task?<br/>(classification, routing)"}
    B -->|"yes"| SM["Small / cheap model<br/>or rules"]
    B -->|"no"| LM["Larger model"]
    SM --> C{"Repeated queries?"}
    LM --> C
    C -->|"yes"| CA["Cache answers /<br/>embeddings"]
    C -->|"no"| R["Limit retrieved chunks,<br/>agent steps, output tokens"]
    CA --> R
    R --> M["Measure quality, P95/P99 latency,<br/>cost per request"]
    M --> OK{"Meets all targets?"}
    OK -->|"quality low"| UP["Better model, reranking,<br/>more context"]
    OK -->|"latency high"| LAT["Stream, parallelise,<br/>smaller model, cache"]
    OK -->|"cost high"| COST["Route to cheaper model,<br/>batch offline jobs, quantize"]
    OK -->|"yes"| D["Deploy with monitoring"]
    UP --> M
    LAT --> M
    COST --> M
```

**Depth.**

- **Routing.** Send easy intents to small open-weight models and hard ones to larger models.
- **Caching.** Exact and semantic caches for repeated questions; cache embeddings.
- **Pipeline limits.** Fewer retrieved chunks after reranking, capped agent steps, shorter outputs.
- **Infrastructure.** Batch offline workloads, use quantization for self-hosted models, autoscale online services.
- **Measure together.** A change that improves quality can hurt latency or cost; compare versions on all three.

**Financial-services example.** A customer-support agent classifies intent with a small model, answers FAQ questions from cache, and uses a larger model only for complex policy questions; overnight document processing runs as batch jobs where latency matters less.

**Trade-offs.** Larger models usually give better quality at higher latency and cost; caching saves both but risks stale answers; quantization reduces cost with possible quality loss.

**Follow-ups.** How do you set a latency budget? How do you estimate cost per conversation? When is self-hosting cheaper than an API?

**What interviewers look for.** Requirements first, measurement of all three dimensions, and practical optimisation levers.

---

### R3-Q4. Describe a situation where you had to make a difficult technical decision

**30-second answer.** Describe the options, the criteria (quality, control, cost, risk, team skills, deadlines), how you gathered evidence, the decision, and the outcome. Show that you weighed trade-offs and could revisit the decision with new evidence.

**STAR template.**

- **Situation:** the decision and why it was hard.
- **Task:** criteria and constraints.
- **Action:** options compared, prototype or benchmark, stakeholders consulted.
- **Result:** decision, outcome "[your measured result]", what you would revisit.

**Worked example (adapt it): CrewAI Flow vs LangGraph for a triage router.**

- **Situation:** a support-triage router needed branching, persistence and human review; both CrewAI Flows and LangGraph could build it. (See the [comparison in the CrewAI guide](../06-workflows-and-routing/CREWAI-CREWS-AND-FLOWS.md#18-same-support-triage-router-in-crewai-flow-and-langgraph).)
- **Task:** choose the framework that gives enough control and debuggability for review steps without unnecessary complexity.
- **Action:** built the same router in both, compared lines of code, how explicit state and checkpoints are, and model calls per ticket; checked tracing support.
- **Result:** "[your decision and measured result]"; documented the trade-offs so the team could revisit later.

**Follow-ups.** Who disagreed, and how did you handle it? What data changed your mind? What would make you switch?

**What interviewers look for.** Structured comparison, evidence, awareness of trade-offs, and communication with stakeholders.

---

### R3-Q5. How do you collaborate with product, engineering, and business teams?

**30-second answer.** Align early on the problem, success metrics and risk constraints with product and business stakeholders; agree interfaces, data access and operational requirements with engineering; and keep everyone informed with demos, evaluation reports and clear documentation. Translate model metrics into business outcomes and involve risk, compliance and operations teams early in financial services.

**STAR template.**

- **Situation:** a cross-team project and its goal.
- **Task:** your role in coordination.
- **Action:** how you gathered requirements, communicated trade-offs, resolved disagreements.
- **Result:** outcome "[your measured result]" and improved ways of working.

**Worked example (adapt it): RAG evaluation demo for stakeholders.**

- **Situation:** stakeholders wanted to know whether a retrieval assistant was good enough to pilot. (See the [LangSmith RAG eval demo](../examples/langsmith-rag-eval/README.md).)
- **Task:** make quality measurable and understandable for product and business teams.
- **Action:** agreed evaluation questions with stakeholders, built a synthetic dataset, reported retrieval and groundedness scores and latency percentiles, and explained failure cases in plain language.
- **Result:** "[your measured result]"; the team agreed on acceptance criteria for the next iteration.

**Follow-ups.** How do you explain model limitations to non-technical stakeholders? How do you handle conflicting priorities? How do you work with compliance?

**What interviewers look for.** Clear communication, shared metrics, early involvement of risk and operations, and constructive conflict handling.

---

## Quick revision checklist

- [ ] Explain the neural network training loop and draw it.
- [ ] Write the SGD update and compare batch, SGD and mini-batch.
- [ ] Explain backpropagation with a small computational graph and match losses to tasks.
- [ ] Contrast BERT and GPT: encoder vs decoder, attention mask, pretraining objective.
- [ ] Write the cosine similarity formula and explain normalisation.
- [ ] Draw the RAG pipeline with hybrid retrieval and reranking.
- [ ] List evaluation metrics for ML, RAG and agents.
- [ ] Walk through the financial-services agent architecture, including security, HITL and model risk.
- [ ] Explain Graph RAG indexing and local vs global search.
- [ ] Describe memory tiers and context management.
- [ ] Contrast MCP and A2A.
- [ ] Describe guardrail layers and evaluation layers.
- [ ] Explain privacy and access control end to end.
- [ ] Describe the MLOps loop and PSI.
- [ ] Prepare STAR stories with your own measured results.
