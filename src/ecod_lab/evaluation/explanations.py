"""Explain the winning total-score branch of the repository's ECODPaper."""

import numpy as np


def explain_ecod(model, X):
    # Reuse the model's inclusive tails and its fitted training reference.
    left, right = model._compute_tail_probabilities(X)
    left = np.clip(left, 1 / model.n_samples_, 1)
    right = np.clip(right, 1 / model.n_samples_, 1)
    auto = np.where(model.skewness_[None, :] < 0, left, right)
    contributions = -np.log(np.stack([left, right, auto], axis=1))
    branch_index = np.argmax(contributions.sum(axis=2), axis=1)
    winning = contributions[np.arange(len(left)), branch_index]
    scores = model.decision_function(X)
    if not np.allclose(winning.sum(axis=1), scores, rtol=1e-12, atol=1e-12):
        raise ValueError("Explanation no longer matches ECODPaper's score rule.")
    return {"scores": scores, "contributions": winning,
            "branch": np.array(["left", "right", "auto"])[branch_index],
            "left_tail": left, "right_tail": right}
