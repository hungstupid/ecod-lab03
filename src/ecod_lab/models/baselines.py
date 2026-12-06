"""Ba mô hình đối chứng: Isolation Forest, LOF, HBOS.

Quy ước chung (khớp ECODPaper):
  - fit(X) chỉ nhận dữ liệu, KHÔNG nhận nhãn.
  - decision_function(X) trả mảng (m,); điểm LỚN hơn = BẤT THƯỜNG hơn.
  - Có thể chấm điểm dữ liệu mới (novelty): LOF dùng novelty=True.
Nguồn: scikit-learn (IsolationForest, LocalOutlierFactor, giấy phép BSD-3-Clause);
PyOD (HBOS, giấy phép BSD-2-Clause) nếu cài, nếu không dùng bản numpy tương đương
(KHÔNG bit-exact với PyOD).
"""
from __future__ import annotations

from numbers import Integral, Real

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor
from sklearn.utils.validation import check_array


def _as_2d(X):
    return check_array(X, dtype=float)


def _sklearn_anomaly_scores(model, X):
    if model is None:
        raise RuntimeError("Call fit before decision_function.")
    return -model.score_samples(_as_2d(X))


class IForestBaseline:
    """sklearn.IsolationForest. score_samples nhỏ = bất thường -> đảo dấu."""

    def __init__(self, n_estimators=100, max_samples="auto", random_state=0):
        self.params = dict(n_estimators=n_estimators, max_samples=max_samples,
                           random_state=random_state)

    def fit(self, X):
        self.model_ = IsolationForest(**self.params).fit(_as_2d(X))
        return self

    def decision_function(self, X):
        return _sklearn_anomaly_scores(getattr(self, "model_", None), X)


class LOFBaseline:
    """sklearn.LocalOutlierFactor(novelty=True). Đảo dấu score_samples."""

    def __init__(self, n_neighbors=20):
        self.params = dict(n_neighbors=n_neighbors, novelty=True)

    def fit(self, X):
        X = _as_2d(X)
        if len(X) < 2:
            raise ValueError("LOF requires at least 2 training samples.")
        n_neighbors = self.params["n_neighbors"]
        if not isinstance(n_neighbors, Integral) or isinstance(n_neighbors, bool) or n_neighbors < 1:
            raise ValueError("n_neighbors must be a positive integer.")
        # n_neighbors có thể bị cắt nếu tập train nhỏ hơn tham số yêu cầu;
        # lưu giá trị THỰC TẾ đã dùng để ghi đúng vào báo cáo/cấu hình.
        used = min(n_neighbors, len(X) - 1)
        self.model_ = LocalOutlierFactor(**{**self.params, "n_neighbors": used}).fit(X)
        self.n_neighbors_used_ = used
        return self

    def decision_function(self, X):
        return _sklearn_anomaly_scores(getattr(self, "model_", None), X)


class HBOSBaseline:
    """HBOS. Dùng PyOD nếu có; nếu không dùng bản numpy (histogram tĩnh,
    điểm = sum_j log(1/(density_j + alpha)), ngoài khoảng -> density = 0)."""

    def __init__(self, n_bins=10, alpha=0.1, tol=0.5, use_pyod=True):
        # Tham số thuật toán HBOS, cùng quy ước self.params với IForest/LOF
        # (để ghi cấu hình/tái lập kết quả nhất quán giữa ba model).
        self.params = dict(n_bins=n_bins, alpha=alpha, tol=tol)

        # use_pyod điều khiển lựa chọn backend (môi trường chạy), không phải
        # tham số thuật toán, nên tách riêng khỏi self.params.
        self.use_pyod = use_pyod
        self.n_bins, self.alpha, self.tol = n_bins, alpha, tol

    def fit(self, X):
        X = _as_2d(X)
        if self.use_pyod:
            try:
                from pyod.models.hbos import HBOS
            except ModuleNotFoundError as exc:
                if exc.name != "pyod":
                    raise
            else:
                self.model_ = HBOS(n_bins=self.n_bins, alpha=self.alpha, tol=self.tol).fit(X)
                self.backend_ = "pyod"
                self.n_features_in_ = X.shape[1]
                return self
        if not isinstance(self.alpha, Real) or not np.isfinite(self.alpha) or self.alpha <= 0:
            raise ValueError("alpha must be finite and positive.")
        if not isinstance(self.tol, Real) or not np.isfinite(self.tol) or self.tol < 0:
            raise ValueError("tol must be finite and nonnegative.")
        histograms, edges = [], []
        for j in range(X.shape[1]):
            with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
                h, e = np.histogram(X[:, j], bins=self.n_bins, density=True)
                widths = np.diff(e)
            if not h.size or not np.isfinite(h).all() or not np.isfinite(widths).all() or np.any(widths <= 0):
                raise ValueError("HBOS requires finite histogram densities and positive bin widths.")
            histograms.append(h / h.max() if h.max() > 0 else h)
            edges.append(e)
        self.hist_, self.edges_ = histograms, edges
        self.backend_ = "numpy"
        self.n_features_in_ = X.shape[1]
        return self

    def decision_function(self, X):
        if not hasattr(self, "n_features_in_"):
            raise RuntimeError("Call fit before decision_function.")
        X = _as_2d(X)
        if X.shape[1] != self.n_features_in_:
            raise ValueError("X must have the same number of features as train.")
        if self.backend_ == "pyod":
            # PyOD đã theo đúng quy ước "điểm lớn = bất thường hơn" nên
            # KHÔNG đảo dấu ở đây (khác với IForest/LOF phía trên).
            return np.asarray(self.model_.decision_function(X))
        score = np.zeros(len(X))
        subnormal_alpha = self.alpha < np.finfo(float).tiny
        for j, (h, e) in enumerate(zip(self.hist_, self.edges_)):
            idx = np.clip(np.searchsorted(e, X[:, j], side="right") - 1, 0, len(h) - 1)
            dens = h[idx].copy()
            with np.errstate(over="ignore"):
                lower = e[0] - self.tol * (e[1] - e[0])
                upper = e[-1] + self.tol * (e[-1] - e[-2])
            outside = (X[:, j] < lower) | (X[:, j] > upper)
            dens[outside] = 0.0
            if subnormal_alpha:
                score -= np.log(dens + self.alpha)
            else:
                score += np.log(1.0 / (dens + self.alpha))
        return score


BASELINES = {"iforest": IForestBaseline, "lof": LOFBaseline, "hbos": HBOSBaseline}


def make_model(name, **kwargs):
    """Điểm gọi chung cho pipeline của Hưng: make_model('lof', n_neighbors=20)."""
    return BASELINES[name](**kwargs)
