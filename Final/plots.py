"""绘制收敛曲线、参数对比和稀疏向量恢复结果。"""

import matplotlib.pyplot as plt
import numpy as np


def save(fig, path):
    for ax in fig.axes:
        ax.grid(alpha=0.2)
        ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=180)
    plt.close(fig)


def plot_comparison(runs, output):
    fig, (cost, error) = plt.subplots(1, 2, figsize=(11, 4))
    for run in runs:
        cost.semilogy(run.objective, label=run.method)
        error.semilogy(run.error, label=run.method)
    cost.set(xlabel="Iteration", ylabel="Objective")
    error.set(xlabel="Iteration", ylabel="L2 recovery error")
    fig.suptitle(f"Fixed lambda = {runs[0].lam:g}")
    save(fig, output / "convergence.png")


def plot_recovery(runs, truth, output):
    fig, axes = plt.subplots(2, 2, figsize=(11, 6), sharey=True)
    support = np.flatnonzero(truth)
    for ax, run in zip(axes.flat, runs):
        ax.vlines(support, 0, truth[support], color="black", label="Truth")
        ax.scatter(np.arange(truth.size), run.solution, s=10, label="Estimate")
        ax.set(title=f"{run.method}, L2 error = {run.error[-1]:.3g}", xlabel="Coordinate")
    save(fig, output / "recovery.png")


def group_methods(runs):
    groups = {}
    for run in runs:
        groups.setdefault(run.method, []).append(run)
    return groups


def plot_parameters(runs, output):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for ax, (name, group) in zip(axes.flat, group_methods(runs).items()):
        for run in group:
            ax.semilogy(run.objective, label=f"{run.parameter} = {run.value:.4g}")
        ax.set(title=name, xlabel="Iteration", ylabel="Objective")
    fig.suptitle(f"Fixed lambda = {runs[0].lam:g}")
    save(fig, output / "parameters.png")


def plot_regularization(runs, output):
    fig, ax = plt.subplots(figsize=(7, 4))
    # 不同 λ 对应不同目标函数，用同一真值下的恢复误差比较。
    for name, group in group_methods(runs).items():
        lambdas = [run.lam for run in group]
        errors = [run.error[-1] for run in group]
        ax.semilogx(lambdas, errors, marker="o", label=name)
    ax.set(xlabel="Lambda", ylabel="Final L2 recovery error")
    save(fig, output / "regularization.png")
