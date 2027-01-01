"""项目三 任务 1：手写 GMM-EM（纯 NumPy 实现）。

禁止导入 sklearn 中的 GaussianMixture 或 scipy.stats.multivariate_normal。
请完成 GMMFromScratch 中标注 TODO 的 3 个核心方法：
  1. compute_log_likelihood(self, X)
  2. e_step(self, X)
  3. m_step(self, X, resp)
其余初始化、fit 主循环、K-Means 基线和绘图函数已提供。
"""

from __future__ import annotations

import os
import numpy as np


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


class GMMFromScratch:
    def __init__(
        self,
        n_components: int,
        max_iter: int = 150,
        tol: float = 1e-4,
        reg_covar: float = 1e-6,
        random_state: int = 42,
    ) -> None:
        self.n_components = int(n_components)
        self.max_iter = int(max_iter)
        self.tol = float(tol)
        self.reg_covar = float(reg_covar)
        self.random_state = int(random_state)

        self.weights_: np.ndarray | None = None      # (K,)
        self.means_: np.ndarray | None = None        # (K, D)
        self.covariances_: np.ndarray | None = None  # (K, D, D)
        self.log_likelihood_history_: list[float] = []

    def _init_params(self, X: np.ndarray) -> None:
        rng = np.random.default_rng(self.random_state)
        n_samples, n_features = X.shape
        # K-Means++ 风格随机选择初始化均值，降低劣质初始点概率
        chosen = [int(rng.integers(0, n_samples))]
        for _ in range(1, self.n_components):
            dists = np.min(
                np.stack([np.sum((X - X[idx]) ** 2, axis=1) for idx in chosen], axis=1),
                axis=1,
            )
            total = float(np.sum(dists))
            if not np.isfinite(total) or total <= 0.0:
                chosen.append(int(rng.integers(0, n_samples)))
            else:
                probs = dists / total
                probs = probs / probs.sum()
                chosen.append(int(rng.choice(n_samples, p=probs)))
        self.means_ = X[chosen].astype(np.float64).copy()
        self.weights_ = np.full(self.n_components, 1.0 / self.n_components, dtype=np.float64)
        global_cov = np.cov(X, rowvar=False)
        if global_cov.ndim == 0:
            global_cov = np.array([[float(global_cov)]], dtype=np.float64)
        global_cov = 0.5 * (global_cov + global_cov.T) + self.reg_covar * np.eye(n_features)
        self.covariances_ = np.stack([global_cov.copy() for _ in range(self.n_components)], axis=0)
        self.log_likelihood_history_ = []

    def compute_log_likelihood(self, X: np.ndarray) -> np.ndarray:
        """计算每个样本在每个高斯分量下的加权对数概率密度：
            weighted_log_prob[n, k] = log(pi_k) + log N(x_n | mu_k, Sigma_k)

        参数:
            X: (N, D)
        返回:
            weighted_log_prob: (N, K)
        """
        X = np.asarray(X, dtype=np.float64)
        # TODO: 实现多元高斯加权对数概率密度
        # 提示：
        #   1. _init_params 与 m_step 已在协方差上加入 self.reg_covar * I，此处直接使用 self.covariances_[k]；
        #      若调用方手动传入未正则化且非正定的矩阵（如 sign <= 0），再做对称化并加上 self.reg_covar * np.eye(D) 以保证正定。
        #   2. 使用 np.linalg.slogdet(cov) 获取 log|Sigma_k|。
        #   3. 使用 np.linalg.solve（或 Cholesky 分解）计算马氏距离 (x-mu)^T Sigma^-1 (x-mu)。
        #   4. 加上 np.log(np.clip(self.weights_[k], 1e-12, None))。
        raise NotImplementedError("请完成 GMMFromScratch.compute_log_likelihood")

    def e_step(self, X: np.ndarray) -> tuple[np.ndarray, float]:
        """E 步：计算后验概率（责任度）resp 和样本总对数边际似然。

        参数:
            X: (N, D)
        返回:
            resp: (N, K)，每行非负且和为 1
            total_log_likelihood: float
        """
        X = np.asarray(X, dtype=np.float64)
        # TODO: 调用 self.compute_log_likelihood(X)，并使用 Log-Sum-Exp 技巧计算归一化对数似然与 resp
        raise NotImplementedError("请完成 GMMFromScratch.e_step")

    def m_step(self, X: np.ndarray, resp: np.ndarray) -> None:
        """M 步：根据责任度 resp 原地更新 weights_、means_、covariances_。

        参数:
            X: (N, D)
            resp: (N, K)
        """
        X = np.asarray(X, dtype=np.float64)
        resp = np.asarray(resp, dtype=np.float64)
        # TODO: 按 GMM-EM 闭式解更新权重、均值与协方差矩阵；
        # 协方差矩阵更新后请做对称化 0.5 * (cov + cov.T) 并加上 self.reg_covar * np.eye(D)。
        raise NotImplementedError("请完成 GMMFromScratch.m_step")

    def fit(self, X: np.ndarray) -> "GMMFromScratch":
        X = np.asarray(X, dtype=np.float64)
        self._init_params(X)
        prev_ll = -np.inf
        for _ in range(self.max_iter):
            resp, ll = self.e_step(X)
            self.log_likelihood_history_.append(float(ll))
            self.m_step(X, resp)
            if abs(ll - prev_ll) < self.tol:
                break
            prev_ll = ll
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        resp, _ = self.e_step(X)
        return resp

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.argmax(self.predict_proba(X), axis=1)

    def score(self, X: np.ndarray) -> float:
        """返回样本的平均对数似然。"""
        X = np.asarray(X, dtype=np.float64)
        _, total_ll = self.e_step(X)
        return float(total_ll / len(X))


def kmeans_baseline(
    X_train: np.ndarray,
    X_test: np.ndarray,
    n_clusters: int,
    max_iter: int = 100,
    random_state: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """纯 NumPy K-Means 基线，供与 GMM 对比可视化。"""
    rng = np.random.default_rng(random_state)
    X_train = np.asarray(X_train, dtype=np.float64)
    X_test = np.asarray(X_test, dtype=np.float64)
    init_idx = rng.choice(len(X_train), size=n_clusters, replace=False)
    centers = X_train[init_idx].copy()

    labels_train = np.full(len(X_train), -1, dtype=np.int64)
    for _ in range(max_iter):
        dists = np.sum((X_train[:, None, :] - centers[None, :, :]) ** 2, axis=2)
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels_train):
            break
        labels_train = new_labels
        for k in range(n_clusters):
            mask = labels_train == k
            if np.any(mask):
                centers[k] = X_train[mask].mean(axis=0)

    dists_test = np.sum((X_test[:, None, :] - centers[None, :, :]) ** 2, axis=2)
    labels_test = np.argmin(dists_test, axis=1)
    return labels_train, labels_test, centers


def plot_gmm_vs_kmeans(results: list[dict], out_path: str) -> None:
    """绘制 3 组数据集上 K-Means 与 GMM 的测试集聚类对比图。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    n = len(results)
    fig, axes = plt.subplots(n, 2, figsize=(10, 3.6 * n), squeeze=False)
    for row, item in enumerate(results):
        X = item["X_test"]
        km_labels = item["kmeans_pred"]
        gmm_labels = item["gmm_pred"]
        name = item["name"]

        ax0 = axes[row, 0]
        ax0.scatter(X[:, 0], X[:, 1], c=km_labels, s=16, cmap="tab10", alpha=0.85)
        ax0.set_title(f"{name} - K-Means (Test Set)")
        ax0.grid(alpha=0.25)

        ax1 = axes[row, 1]
        ax1.scatter(X[:, 0], X[:, 1], c=gmm_labels, s=16, cmap="tab10", alpha=0.85)
        ax1.set_title(f"{name} - GMM-EM (Test AvgLL={item['test_avg_ll']:.3f})")
        ax1.grid(alpha=0.25)

    _ensure_parent_dir(out_path)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_em_loglik(results: list[dict], out_path: str) -> None:
    """绘制 3 组数据集的训练集对数似然迭代收敛曲线。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(results), figsize=(4.5 * len(results), 3.6), squeeze=False)
    for col, item in enumerate(results):
        ax = axes[0, col]
        hist = item["ll_history"]
        ax.plot(range(1, len(hist) + 1), hist, marker="o", markersize=3)
        ax.set_title(item["name"])
        ax.set_xlabel("EM Iteration")
        ax.set_ylabel("Train Total Log-Likelihood")
        ax.grid(alpha=0.3)

    _ensure_parent_dir(out_path)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
