"""各算法从零开始，每次迭代只返回可直接代入原目标的全局向量。"""

import numpy as np

from problem import NODES


def shrink(x, threshold):
    return np.sign(x) * np.maximum(np.abs(x) - threshold, 0)


def prox_step(problem, x, lam, step):
    return shrink(x - step * problem.gradient(x), step * lam)


def pg(problem, lam, step):
    x = np.zeros(problem.A.shape[1])
    while True:
        x = prox_step(problem, x, lam, step)
        yield x


def fista(problem, lam, step):
    x = y = np.zeros(problem.A.shape[1])
    t = 1.0
    while True:
        next_x = prox_step(problem, y, lam, step)
        next_t = (1 + np.sqrt(1 + 4 * t**2)) / 2
        # 外推点只用于下一次求梯度，记录目标值时仍使用邻近步的解。
        y = next_x + (t - 1) / next_t * (next_x - x)
        x, t = next_x, next_t
        yield x


def subgradient(problem, lam, step):
    x = np.zeros(problem.A.shape[1])
    k = 1
    while True:
        # 零点的次梯度可取 [-1, 1] 中任意值，sign(0) 固定取 0。
        direction = problem.gradient(x) + lam * np.sign(x)
        x = x - (step / np.sqrt(k)) * direction
        yield x
        k += 1


def local_maps(A, rho):
    # 用 A_i^T (A_i A_i^T + ρI)^(-1) 更新局部解。
    # 每个节点只需求解一次 5 阶系统，避免反复求解 200 阶系统。
    gram = A @ A.transpose(0, 2, 1)
    return np.linalg.solve(gram + rho * np.eye(A.shape[1]), A).transpose(0, 2, 1)


def local_step(A, b, maps, center):
    residual = b - A @ center
    return center + maps @ residual


def admm(problem, lam, rho):
    # 保留列向量维度，让矩阵乘法按节点批量计算。
    A = problem.A.reshape(NODES, -1, problem.A.shape[1])
    b = problem.b.reshape(NODES, -1, 1)
    maps = local_maps(A, rho)
    z = np.zeros((A.shape[2], 1))
    u = np.zeros((NODES, *z.shape))

    while True:
        x = local_step(A, b, maps, z - u)
        # 正则项只计一次，合并所有节点的二次罚项后系数为 Nρ。
        z = shrink((x + u).mean(axis=0), lam / (NODES * rho))
        u += x - z
        yield z[:, 0]
