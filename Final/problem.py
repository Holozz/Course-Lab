"""十节点稀疏恢复问题。矩阵的连续五行对应一个节点。"""

from dataclasses import dataclass

import numpy as np

NODES = 10
ROWS = 5
DIM = 200
SPARSITY = 5


@dataclass
class Problem:
    A: np.ndarray
    b: np.ndarray
    truth: np.ndarray

    def gradient(self, x):
        return self.A.T @ (self.A @ x - self.b)

    def objective(self, x, lam):
        residual = self.A @ x - self.b
        return 0.5 * (residual @ residual) + lam * np.abs(x).sum()

    def error(self, x):
        return np.linalg.norm(x - self.truth)


def generate(seed):
    rng = np.random.default_rng(seed)
    truth = np.zeros(DIM)
    support = rng.choice(DIM, SPARSITY, replace=False)
    truth[support] = rng.standard_normal(SPARSITY)

    A = rng.standard_normal((NODES * ROWS, DIM))
    # normal 接受标准差，题目给的是方差。
    noise = rng.normal(0, np.sqrt(0.1), NODES * ROWS)
    return Problem(A, A @ truth + noise, truth)
