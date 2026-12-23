"""第 19 讲实验。依赖 Python 3.10+、NumPy 和 Matplotlib。

运行入口为 python experiment.py。种子、参数网格和预算集中在下方。
图表保存到脚本所在目录的 results/。
"""

from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

SEED = 20261216
X_STAR = -1 / 3
X_START = 3.0
COMPONENTS = 2
REPEATS = 256
STEPS = 240
GRAD_BUDGET = 240
PERIOD = 20
BASE_RATE = 0.1
BASE_BETA = 0.9
BASE_EPOCH = 8
RATES = (0.025, 0.05, 0.1, 0.2, 0.4)
BETAS = (0.0, 0.5, 0.9, 0.99)
EPOCHS = (2, 4, 8, 16)


def component_grad(x, index):
    """分量下标为 0 或 1，可广播到多个独立重复。"""
    return np.where(index == 0, x - 1, 2 * (x + 1))


def full_grad(x):
    return 1.5 * x + 0.5


def value_error(x):
    # 使用配方后的表达式，避免接近最优点时两个函数值相减。
    return 0.75 * (x - X_STAR) ** 2


def error_stats(estimates, target):
    """对同一时刻的独立重复求经验矩，保留时间轴。"""
    bias_squared = (estimates.mean(axis=0) - target) ** 2
    variance = estimates.var(axis=0)
    mse = ((estimates - target) ** 2).mean(axis=0)
    return bias_squared, variance, mse


def plot_momentum_stats(output, rng):
    steps = np.arange(160)
    fixed = np.full(steps.shape, 1.0)
    moving = (-1.0) ** (steps // PERIOD)
    indices = rng.integers(COMPONENTS, size=(4096, len(steps)))
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), layout="constrained")
    for row, (name, positions) in enumerate((("Fixed", fixed), ("Moving", moving))):
        gradients = component_grad(positions, indices)
        target = full_grad(positions)
        for beta in BETAS:
            moment = np.zeros(gradients.shape[0])
            raw = np.empty_like(gradients)
            for k, gradient in enumerate(gradients.T):
                moment = beta * moment + (1 - beta) * gradient
                raw[:, k] = moment
            # 第 k 列是吸收 g_k 后的 m_{k+1}，因此归一化指数从 1 开始。
            corrected = raw / (1 - beta ** (steps + 1))
            for estimates, style, label in ((raw, "--", "raw"), (corrected, "-", "corrected")):
                for col, (metric, values) in enumerate(zip(
                    ("Bias squared", "Variance", "MSE"), error_stats(estimates, target)
                )):
                    ax = axes[row, col]
                    ax.plot(steps, values, style, label=f"beta={beta:g}, {label}")
                    ax.set(title=f"{name}: {metric}", xlabel="Gradient sample k")
    axes[0, 2].legend(fontsize=7)
    fig.savefig(output / "momentum_stats.png", dpi=160)
    plt.close(fig)


def plot_svrg_variance(output):
    references = np.linspace(-5, 5, 401)
    indices = np.arange(COMPONENTS)[:, None]
    # 同一分量同时用于当前点与参考点。枚举两种分量，直接算总体方差。
    estimates = (
        component_grad(X_STAR, indices)
        - component_grad(references, indices)
        + full_grad(references)
    )
    sgd_variance = component_grad(X_STAR, np.arange(COMPONENTS)).var()
    fig, ax = plt.subplots(layout="constrained")
    ax.plot(references, estimates.var(axis=0), label="SVRG")
    ax.axhline(sgd_variance, linestyle="--", label="SGD")
    ax.set(xlabel="Reference point", ylabel="Variance at the optimum")
    ax.legend()
    fig.savefig(output / "svrg_variance.png", dpi=160)
    plt.close(fig)


@dataclass(frozen=True)
class Config:
    method: str
    rate: float
    beta: float = 0.0
    epoch: int = 1


@dataclass
class Trace:
    cost: np.ndarray
    error: np.ndarray


def optimize(config, indices):
    """并行维护独立轨迹。每列推进一次更新，成本为每条轨迹的查询次数。"""
    repeats, steps = indices.shape
    x = np.full(repeats, X_START)
    moment = np.zeros(repeats)
    error = np.empty(steps + 1)
    cost = np.zeros(steps + 1, dtype=int)
    error[0] = value_error(x).mean()
    for k, index in enumerate(indices.T):
        queries = 1
        if config.method == "SVRG":
            if k % config.epoch == 0:
                reference = x.copy()
                # 参考点取上阶段末点。完整梯度实际枚举两个分量并计入成本。
                reference_grad = sum(
                    component_grad(reference, i) for i in range(COMPONENTS)
                ) / COMPONENTS
                queries += COMPONENTS
            # 当前实现不缓存分量梯度，因此每次差分计两次查询。
            direction = component_grad(x, index) - component_grad(reference, index) + reference_grad
            queries += 1
        else:
            direction = component_grad(x, index)
            if config.method == "Momentum":
                moment = config.beta * moment + (1 - config.beta) * direction
                direction = moment
        x -= config.rate * direction
        cost[k + 1] = cost[k] + queries
        error[k + 1] = value_error(x).mean()
    return Trace(cost, error)


def parameter_grids():
    return (
        [Config("SGD", rate) for rate in RATES],
        [Config("Momentum", rate, beta=beta) for rate in RATES for beta in BETAS],
        [Config("SVRG", rate, epoch=epoch) for rate in RATES for epoch in EPOCHS],
    )


def select_config(grid, indices):
    def score(config):
        trace = optimize(config, indices)
        # 预算落在两次更新之间时，只能使用已完成的最后一个迭代点。
        last = np.searchsorted(trace.cost, GRAD_BUDGET, side="right") - 1
        return trace.error[last]

    return min(grid, key=score)


def plot_comparison(output, tuning_rng, evaluation_rng):
    shape = (REPEATS, STEPS)
    tuning = tuning_rng.integers(COMPONENTS, size=shape)
    evaluation = evaluation_rng.integers(COMPONENTS, size=shape)
    baseline = (
        Config("SGD", BASE_RATE),
        Config("Momentum", BASE_RATE, beta=BASE_BETA),
        Config("SVRG", BASE_RATE, epoch=BASE_EPOCH),
    )
    # 同组方法共享样本索引，调参和最终绘图使用独立随机流。
    tuned = tuple(select_config(grid, tuning) for grid in parameter_grids())
    fig, axes = plt.subplots(2, 2, figsize=(11, 8), layout="constrained")
    for row, (name, configs) in enumerate((("Shared learning rate", baseline), ("Tuned", tuned))):
        for config in configs:
            trace = optimize(config, evaluation)
            label = f"{config.method}, lr={config.rate:g}"
            if config.method == "Momentum":
                label += f", beta={config.beta:g}"
            if config.method == "SVRG":
                label += f", epoch={config.epoch}"
            axes[row, 0].plot(np.arange(STEPS + 1), trace.error, label=label)
            # 在梯度预算轴上保留最近一次已完成更新的值。
            budget = np.arange(GRAD_BUDGET + 1)
            completed = np.searchsorted(trace.cost, budget, side="right") - 1
            axes[row, 1].step(budget, trace.error[completed], where="post", label=label)
        for ax, xlabel in zip(axes[row], ("Updates", "Component gradient evaluations")):
            ax.set(title=name, xlabel=xlabel, ylabel="Mean objective gap")
            ax.legend(fontsize=8)
    fig.savefig(output / "algorithm_comparison.png", dpi=160)
    plt.close(fig)


def main():
    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    seeds = np.random.SeedSequence(SEED).spawn(3)
    momentum_rng, tuning_rng, evaluation_rng = map(np.random.default_rng, seeds)
    plot_momentum_stats(output, momentum_rng)
    plot_svrg_variance(output)
    plot_comparison(output, tuning_rng, evaluation_rng)


if __name__ == "__main__":
    main()
