"""Small, dependency-light snippets for the JPMorgan Applied AI/ML interview set.

NumPy only, no API keys, no model downloads:
  train_mlp        mini-batch training loop with manual backpropagation (R1-Q1..Q3)
  cosine_similarity / rank_by_similarity   embedding similarity (R1-Q5)
  check_reply      deterministic output guardrail (R2-Q5)
  psi              Population Stability Index drift metric (R2-Q7)

  uv run snippets.py
"""

from __future__ import annotations

import re

import numpy as np


def make_fraud_like_data(n: int = 4000, seed: int = 0):
    """Synthetic, imbalanced binary data standing in for fraud features."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(n, 6))
    score = 1.6 * x[:, 0] - 1.2 * x[:, 1] + 0.8 * x[:, 2] * x[:, 3] - 2.6
    y = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(float)
    return x, y


def train_mlp(x, y, hidden: int = 16, epochs: int = 60, batch: int = 64, lr: float = 0.1, seed: int = 0):
    """One hidden layer (ReLU) + logistic output, binary cross-entropy, mini-batch SGD with momentum.

    Returns (params, history) where history holds the training loss per epoch.
    """
    rng = np.random.default_rng(seed)
    n, d = x.shape
    p = {
        "W1": rng.normal(scale=np.sqrt(2 / d), size=(d, hidden)),  # He init
        "b1": np.zeros(hidden),
        "W2": rng.normal(scale=np.sqrt(1 / hidden), size=(hidden, 1)),
        "b2": np.zeros(1),
    }
    vel = {k: np.zeros_like(v) for k, v in p.items()}
    pos_weight = (y == 0).sum() / max((y == 1).sum(), 1)  # class weighting for imbalance
    history = []
    for _ in range(epochs):
        idx = rng.permutation(n)
        for s in range(0, n, batch):
            xb, yb = x[idx[s:s + batch]], y[idx[s:s + batch]][:, None]
            # forward
            z1 = xb @ p["W1"] + p["b1"]
            a1 = np.maximum(z1, 0)
            logit = a1 @ p["W2"] + p["b2"]
            prob = 1 / (1 + np.exp(-logit))
            # backward: dL/dlogit for weighted BCE with sigmoid
            w = np.where(yb == 1, pos_weight, 1.0)
            dlogit = w * (prob - yb) / len(xb)
            grads = {
                "W2": a1.T @ dlogit,
                "b2": dlogit.sum(axis=0),
            }
            da1 = dlogit @ p["W2"].T
            dz1 = da1 * (z1 > 0)
            grads["W1"] = xb.T @ dz1
            grads["b1"] = dz1.sum(axis=0)
            for k in p:  # SGD with momentum
                vel[k] = 0.9 * vel[k] + grads[k]
                p[k] -= lr * vel[k]
        history.append(bce_loss(predict(p, x), y, pos_weight))
    return p, history


def predict(p, x):
    a1 = np.maximum(x @ p["W1"] + p["b1"], 0)
    return (1 / (1 + np.exp(-(a1 @ p["W2"] + p["b2"]))))[:, 0]


def bce_loss(prob, y, pos_weight=1.0, eps=1e-9):
    prob = np.clip(prob, eps, 1 - eps)
    return float(-np.mean(pos_weight * y * np.log(prob) + (1 - y) * np.log(1 - prob)))


def roc_auc(prob, y):
    order = np.argsort(prob)
    ranks = np.empty_like(order, dtype=float)
    ranks[order] = np.arange(1, len(prob) + 1)
    pos, neg = y == 1, y == 0
    return float((ranks[pos].sum() - pos.sum() * (pos.sum() + 1) / 2) / (pos.sum() * neg.sum()))


def cosine_similarity(a, b) -> float:
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


def rank_by_similarity(query, docs: dict[str, np.ndarray]) -> list[tuple[str, float]]:
    scored = [(name, cosine_similarity(query, vec)) for name, vec in docs.items()]
    return sorted(scored, key=lambda t: t[1], reverse=True)


PROMISE = re.compile(r"refund (has been|is|was) (approved|issued)", re.I)


def check_reply(reply: str, cited_sources: list[str]) -> tuple[bool, str]:
    """Output guardrail for a support agent: no refund promises, must cite a source."""
    if PROMISE.search(reply):
        return False, "Reply promises a refund; refunds need human approval."
    if not cited_sources:
        return False, "Reply has no cited policy source."
    return True, "ok"


def psi(expected, actual, bins: int = 10, eps: float = 1e-6) -> float:
    edges = np.quantile(expected, np.linspace(0, 1, bins + 1))
    edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(actual, edges)[0] / len(actual)
    e, a = np.clip(e, eps, None), np.clip(a, eps, None)
    return float(np.sum((a - e) * np.log(a / e)))


def main() -> None:
    x, y = make_fraud_like_data()
    xt, yt = make_fraud_like_data(seed=1)
    p, hist = train_mlp(x, y)
    print(f"training: loss {hist[0]:.3f} -> {hist[-1]:.3f}, test ROC-AUC {roc_auc(predict(p, xt), yt):.3f}, positives {y.mean():.1%}")

    rng = np.random.default_rng(3)
    base = rng.normal(size=32)
    docs = {
        "dispute a card transaction": base + rng.normal(scale=0.3, size=32),
        "unauthorised charge reported": base + rng.normal(scale=0.4, size=32),
        "quarterly revenue forecast": rng.normal(size=32),
    }
    print("similarity ranking:", [(n, round(s, 3)) for n, s in rank_by_similarity(base, docs)])

    for reply, cites in (("Your refund has been approved.", ["policy#4"]), ("We will review your request.", ["policy#4"]), ("We will review your request.", [])):
        print(f"guardrail {reply!r}: {check_reply(reply, cites)}")

    ref = rng.normal(size=5000)
    print(f"PSI same distribution {psi(ref, rng.normal(size=5000)):.3f}, shifted {psi(ref, rng.normal(loc=0.8, size=5000)):.3f}")


if __name__ == "__main__":
    main()
