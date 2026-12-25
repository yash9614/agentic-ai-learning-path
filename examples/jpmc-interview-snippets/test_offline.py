"""Offline checks for the JPMorgan interview snippets. No keys or downloads needed.

  uv run --locked test_offline.py
"""

import numpy as np

from snippets import (check_reply, cosine_similarity, make_fraud_like_data, predict, psi,
                      rank_by_similarity, roc_auc, train_mlp)

PASSED = 0


def check(name, cond, detail=""):
    global PASSED
    if not cond:
        raise AssertionError(f"FAIL {name} {detail}")
    PASSED += 1
    print(f"ok  {name}")


x, y = make_fraud_like_data()
xt, yt = make_fraud_like_data(seed=1)
p, hist = train_mlp(x, y)
check("training loss decreases", hist[-1] < hist[0], f"{hist[0]:.3f} -> {hist[-1]:.3f}")
auc = roc_auc(predict(p, xt), yt)
check("trained MLP separates classes on held-out data (ROC-AUC > 0.75)", auc > 0.75, f"{auc:.3f}")

check("cosine of identical vectors is 1", abs(cosine_similarity([1, 2, 3], [1, 2, 3]) - 1) < 1e-9)
check("cosine is scale invariant", abs(cosine_similarity([1, 2], [2, 4]) - 1) < 1e-9)
check("cosine of orthogonal vectors is 0", abs(cosine_similarity([1, 0], [0, 1])) < 1e-9)
rng = np.random.default_rng(3)
base = rng.normal(size=32)
ranked = rank_by_similarity(base, {"near": base + rng.normal(scale=0.3, size=32), "far": rng.normal(size=32)})
check("nearest document ranks first", ranked[0][0] == "near")

check("guardrail blocks a refund promise", check_reply("Your refund has been approved.", ["p"])[0] is False)
check("guardrail blocks a reply without citations", check_reply("We will review it.", [])[0] is False)
check("guardrail passes a cited, neutral reply", check_reply("We will review it.", ["p"])[0] is True)

ref = rng.normal(size=5000)
same, shifted = psi(ref, rng.normal(size=5000)), psi(ref, rng.normal(loc=0.8, size=5000))
check("PSI near 0 for the same distribution", same < 0.1, f"{same:.3f}")
check("PSI large after a shift", shifted > 0.25, f"{shifted:.3f}")

print(f"\n{PASSED} checks passed")
