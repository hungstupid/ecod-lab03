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

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor


def _as_2d(X):
    X = np.asarray(X, dtype=float)
    if X.ndim != 2:
        raise ValueError("X phải là mảng 2 chiều (n_mẫu, n_đặc_trưng)")
    return X


class IForestBaseline:
    """sklearn.IsolationForest. score_samples nhỏ = bất thường -> đảo dấu."""

    def __init__(self, n_estimators=100, max_samples="auto", random_state=0):
        self.params = dict(n_estimators=n_estimators, max_samples=max_samples,
                           random_state=random_state)

    def fit(self, X):
        self.model_ = IsolationForest(**self.params).fit(_as_2d(X))
        return self

    def decision_function(self, X):
        return -self.model_.score_samples(_as_2d(X))


class LOFBaseline:
    """sklearn.LocalOutlierFactor(novelty=True). Đảo dấu score_samples."""

    def __init__(self, n_neighbors=20):
        self.params = dict(n_neighbors=n_neighbors, novelty=True)

    def fit(self, X):
        X = _as_2d(X)
        # n_neighbors có thể bị cắt nếu tập train nhỏ hơn tham số yêu cầu;
        # lưu giá trị THỰC TẾ đã dùng để ghi đúng vào báo cáo/cấu hình.
        self.n_neighbors_used_ = min(self.params["n_neighbors"], len(X) - 1)
        self.model_ = LocalOutlierFactor(
            **{**self.params, "n_neighbors": self.n_neighbors_used_}
        ).fit(X)
        return self

    def decision_function(self, X):
        return -self.model_.score_samples(_as_2d(X))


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
        self.backend_ = "numpy"
        if self.use_pyod:
            try:
                from pyod.models.hbos import HBOS
                self.model_ = HBOS(n_bins=self.n_bins, alpha=self.alpha, tol=self.tol).fit(X)
                self.backend_ = "pyod"
                return self
            except ImportError:
                pass
        self.hist_, self.edges_ = [], []
        for j in range(X.shape[1]):
            h, e = np.histogram(X[:, j], bins=self.n_bins, density=True)
            self.hist_.append(h / h.max() if h.max() > 0 else h)
            self.edges_.append(e)
        return self

    def decision_function(self, X):
        X = _as_2d(X)
        if self.backend_ == "pyod":
            # PyOD đã theo đúng quy ước "điểm lớn = bất thường hơn" nên
            # KHÔNG đảo dấu ở đây (khác với IForest/LOF phía trên).
            return np.asarray(self.model_.decision_function(X))
        score = np.zeros(len(X))
        for j, (h, e) in enumerate(zip(self.hist_, self.edges_)):
            idx = np.clip(np.searchsorted(e, X[:, j], side="right") - 1, 0, self.n_bins - 1)
            dens = h[idx].copy()
            width = e[1] - e[0]
            outside = (X[:, j] < e[0] - self.tol * width) | (X[:, j] > e[-1] + self.tol * width)
            dens[outside] = 0.0
            score += np.log(1.0 / (dens + self.alpha))
        return score


BASELINES = {"iforest": IForestBaseline, "lof": LOFBaseline, "hbos": HBOSBaseline}


def make_model(name, **kwargs):
    """Điểm gọi chung cho pipeline của Hưng: make_model('lof', n_neighbors=20)."""
    return BASELINES[name](**kwargs)