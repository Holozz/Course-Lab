"""用 python experiment.py 运行。依赖 NumPy 和 Matplotlib。"""

import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from plots import plot_comparison, plot_parameters, plot_recovery, plot_regularization
from problem import generate
from solvers import admm, fista, pg, subgradient

SEED = 20261227
STEPS = 3000
BASE_LAMBDA = 3.0
LAMBDAS = (0.1, 0.5, 1.0, BASE_LAMBDA, 5.0, 10.0, 20.0)
OUTPUT = Path(__file__).with_name("results")


@dataclass
class Trace:
    method: str
    lam: float
    parameter: str
    value: float
    default: bool
    objective: np.ndarray
    error: np.ndarray
    solution: np.ndarray


def settings(problem):
    # L 是平方损失梯度的 Lipschitz 常数，用它统一不同数据下的步长尺度。
    L = np.linalg.norm(problem.A, 2) ** 2
    steps = (1 / L, 0.5 / L, 0.25 / L)
    # 每组第一个参数用于横向比较，其余只在固定 λ 下改变。
    yield "PG", pg, "step", steps
    yield "FISTA", fista, "step", steps
    yield "ADMM", admm, "rho", (5.0, 1.0, 20.0)
    yield "Subgradient", subgradient, "initial_step", (1 / L, 0.5 / L, 1.5 / L)


def measure(problem, solver, lam, value):
    objective = np.empty(STEPS + 1)
    error = np.empty(STEPS + 1)
    x = np.zeros(problem.A.shape[1])
    objective[0] = problem.objective(x, lam)
    error[0] = problem.error(x)
    updates = solver(problem, lam, value)
    for k in range(1, STEPS + 1):
        x = next(updates)
        objective[k] = problem.objective(x, lam)
        error[k] = problem.error(x)
    return objective, error, x


def sweep(problem):
    for name, solver, parameter, values in settings(problem):
        for i, value in enumerate(values):
            # 基准参数遍历所有 λ，其余参数只跑固定 λ，避免重复计算交点。
            lambdas = LAMBDAS if i == 0 else (BASE_LAMBDA,)
            for lam in lambdas:
                data = measure(problem, solver, lam, value)
                yield Trace(name, lam, parameter, value, i == 0, *data)


def save_summary(traces, truth):
    truth_norm = np.linalg.norm(truth)
    with (OUTPUT / "summary.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["method", "lambda", "parameter", "value", "iterations",
                         "objective", "l2_error", "relative_error"])
        for run in traces:
            writer.writerow([run.method, run.lam, run.parameter, run.value, STEPS,
                             run.objective[-1], run.error[-1], run.error[-1] / truth_norm])


def save_history(traces):
    with (OUTPUT / "history.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["method", "lambda", "parameter", "value", "iteration", "objective", "l2_error"])
        for run in traces:
            params = [run.method, run.lam, run.parameter, run.value]
            history = zip(run.objective, run.error)
            for k, (cost, error) in enumerate(history):
                writer.writerow([*params, k, cost, error])


def main():
    OUTPUT.mkdir(exist_ok=True)
    problem = generate(SEED)
    traces = list(sweep(problem))
    baseline = [run for run in traces if run.default]
    variations = [run for run in traces if run.lam == BASE_LAMBDA]
    comparison = [run for run in variations if run.default]
    save_summary(traces, problem.truth)
    save_history(traces)
    plot_comparison(comparison, OUTPUT)
    plot_recovery(comparison, problem.truth, OUTPUT)
    plot_parameters(variations, OUTPUT)
    plot_regularization(baseline, OUTPUT)


if __name__ == "__main__":
    main()
