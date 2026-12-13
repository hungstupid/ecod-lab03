"""Each call constructs a fresh estimator, including for PyOD ECOD."""

from pyod.models.ecod import ECOD
from pyod.models.hbos import HBOS
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor


def baseline(name, X, seed=None):
    if name == "IForest":
        forest = IsolationForest(
            n_estimators=100, max_samples="auto", random_state=seed, n_jobs=1
        ).fit(X)
        return -forest.score_samples(X)
    if name == "LOF":
        lof = LocalOutlierFactor(
            n_neighbors=min(20, len(X) - 1), novelty=False, n_jobs=1
        ).fit(X)
        return -lof.negative_outlier_factor_
    if name == "HBOS":
        return HBOS(n_bins=10, alpha=0.1, tol=0.5).fit(X).decision_scores_
    if name == "PyOD":
        return ECOD(n_jobs=1).fit(X).decision_scores_
    raise ValueError(name)
