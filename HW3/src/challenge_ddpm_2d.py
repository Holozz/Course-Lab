"""项目三 拓展实验选项 ①（衔接 Lec19）：2D 瑞士卷简化版 DDPM 与 2D VAE 对比。

仅需 CPU 即可在约 30-60 秒内完成训练，用于验证扩散模型的：
  - 前向闭式加噪 q_sample(x0, t)
  - 噪声预测简化训练目标 train_ddpm_2d
  - 逆向逐步采样 p_sample_loop
  - 与 2D VAE 在 RBF 核 MMD^2 分布距离和采样耗时上的权衡

请完成标注 TODO 的 3 处：q_sample、train_ddpm_2d 中的损失行、p_sample_loop。
"""

from __future__ import annotations

import math
import os
import time
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def make_swiss_roll_2d(n_samples: int = 4000, seed: int = 42, noise: float = 0.08) -> np.ndarray:
    """生成标准化后的 2D 瑞士卷点云 (N, 2)。"""
    rng = np.random.default_rng(seed)
    t = rng.uniform(1.5 * np.pi, 4.5 * np.pi, size=n_samples)
    x = t * np.cos(t)
    y = t * np.sin(t)
    pts = np.stack([x, y], axis=1).astype(np.float32)
    pts = (pts - pts.mean(axis=0)) / (pts.std(axis=0) + 1e-8)
    pts += rng.normal(scale=noise, size=pts.shape).astype(np.float32)
    return pts


def make_beta_schedule(T: int = 200, beta_start: float = 1e-4, beta_end: float = 0.02) -> dict[str, torch.Tensor]:
    betas = torch.linspace(beta_start, beta_end, T)
    alphas = 1.0 - betas
    alphas_cumprod = torch.cumprod(alphas, dim=0)
    alphas_cumprod_prev = torch.cat([torch.ones(1), alphas_cumprod[:-1]], dim=0)
    posterior_variance = betas * (1.0 - alphas_cumprod_prev) / (1.0 - alphas_cumprod + 1e-12)
    return {
        "betas": betas,
        "alphas": alphas,
        "alphas_cumprod": alphas_cumprod,
        "sqrt_alphas_cumprod": torch.sqrt(alphas_cumprod),
        "sqrt_one_minus_alphas_cumprod": torch.sqrt(1.0 - alphas_cumprod),
        "posterior_variance": posterior_variance,
    }


def q_sample(
    x0: torch.Tensor,
    t: torch.Tensor,
    sqrt_alphas_cumprod: torch.Tensor,
    sqrt_one_minus_alphas_cumprod: torch.Tensor,
    noise: torch.Tensor | None = None,
) -> tuple[torch.Tensor, torch.Tensor]:
    """DDPM 前向闭式加噪：
        x_t = sqrt(alpha_bar_t) * x_0 + sqrt(1 - alpha_bar_t) * eps

    参数:
        x0: (B, D)
        t: (B,) 长整型时间步，取值 [0, T-1]
        sqrt_alphas_cumprod: (T,)
        sqrt_one_minus_alphas_cumprod: (T,)
        noise: 可选，若为 None 则使用 torch.randn_like(x0)
    返回:
        (x_t, noise)
    """
    # TODO: 实现前向闭式加噪公式（注意将索引系数广播至 (B, 1)）
    raise NotImplementedError("请完成 q_sample")


class SinusoidalTimeEmbedding(nn.Module):
    def __init__(self, dim: int = 32) -> None:
        super().__init__()
        self.dim = dim

    def forward(self, t: torch.Tensor) -> torch.Tensor:
        half = self.dim // 2
        emb = math.log(10000.0) / max(half - 1, 1)
        freqs = torch.exp(torch.arange(half, device=t.device, dtype=torch.float32) * -emb)
        args = t.float().unsqueeze(1) * freqs.unsqueeze(0)
        return torch.cat([torch.sin(args), torch.cos(args)], dim=1)


class NoiseMLP(nn.Module):
    def __init__(self, data_dim: int = 2, hidden_dim: int = 128, time_dim: int = 32) -> None:
        super().__init__()
        self.time_emb = SinusoidalTimeEmbedding(time_dim)
        self.net = nn.Sequential(
            nn.Linear(data_dim + time_dim, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, data_dim),
        )

    def forward(self, x_t: torch.Tensor, t: torch.Tensor) -> torch.Tensor:
        te = self.time_emb(t)
        return self.net(torch.cat([x_t, te], dim=1))


def train_ddpm_2d(
    model: nn.Module,
    ds_loader: torch.utils.data.DataLoader,
    schedule: dict[str, torch.Tensor],
    device: torch.device,
    epochs: int = 200,
    lr: float = 2e-3,
) -> None:
    """训练 2D DDPM 噪声预测网络。"""
    sa = schedule["sqrt_alphas_cumprod"].to(device)
    som = schedule["sqrt_one_minus_alphas_cumprod"].to(device)
    T = sa.shape[0]
    opt = torch.optim.Adam(model.parameters(), lr=lr)

    for _ in range(epochs):
        model.train()
        for xb in ds_loader:
            t = torch.randint(0, T, (xb.size(0),), device=device)
            # TODO: 调用 q_sample 得到 (x_t, noise)，用 model(x_t, t) 预测噪声 eps_pred，
            #       并计算简化训练目标 loss = F.mse_loss(eps_pred, noise)
            raise NotImplementedError("请完成 train_ddpm_2d 中的噪声预测损失")
            opt.zero_grad()
            loss.backward()
            opt.step()


@torch.no_grad()
def p_sample_loop(
    model: nn.Module,
    shape: tuple[int, int],
    schedule: dict[str, torch.Tensor],
    device: torch.device,
) -> torch.Tensor:
    """DDPM 逆向逐步去噪采样（从 x_T ~ N(0, I) 迭代至 x_0）。"""
    model.eval()
    betas = schedule["betas"].to(device)
    alphas = schedule["alphas"].to(device)
    sqrt_one_minus_alphas_cumprod = schedule["sqrt_one_minus_alphas_cumprod"].to(device)
    posterior_variance = schedule["posterior_variance"].to(device)
    T = betas.shape[0]

    # TODO: 实现逆向采样循环：
    #   0. 初始化 x = torch.randn(shape, device=device)
    #   1. for step in reversed(range(T)):
    #   2.   t = torch.full((shape[0],), step, device=device, dtype=torch.long)
    #   3.   eps_pred = model(x, t)
    #   4.   mean = (1 / sqrt(alpha_t)) * (x - (beta_t / sqrt(1 - alpha_bar_t)) * eps_pred)
    #   5.   若 step > 0，则 x = mean + sqrt(posterior_variance[step]) * torch.randn_like(x)；否则 x = mean
    #   6. 返回最终 x
    raise NotImplementedError("请完成 p_sample_loop")


def compute_rbf_mmd(x: np.ndarray, y: np.ndarray, sigma: float = 0.5) -> float:
    """有偏 RBF 核 MMD^2（V-statistic，越小表示两组分布越接近）。"""
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    d_xx = np.sum((x[:, None, :] - x[None, :, :]) ** 2, axis=2)
    d_yy = np.sum((y[:, None, :] - y[None, :, :]) ** 2, axis=2)
    d_xy = np.sum((x[:, None, :] - y[None, :, :]) ** 2, axis=2)
    gamma = 1.0 / (2.0 * sigma * sigma)
    k_xx = np.exp(-gamma * d_xx)
    k_yy = np.exp(-gamma * d_yy)
    k_xy = np.exp(-gamma * d_xy)
    return float(max(k_xx.mean() + k_yy.mean() - 2.0 * k_xy.mean(), 0.0))


class ToyVAE2D(nn.Module):
    def __init__(self, data_dim: int = 2, latent_dim: int = 4, hidden_dim: int = 64) -> None:
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(data_dim, hidden_dim), nn.ReLU(), nn.Linear(hidden_dim, hidden_dim), nn.ReLU())
        self.mu = nn.Linear(hidden_dim, latent_dim)
        self.logvar = nn.Linear(hidden_dim, latent_dim)
        self.dec = nn.Sequential(nn.Linear(latent_dim, hidden_dim), nn.ReLU(), nn.Linear(hidden_dim, hidden_dim), nn.ReLU(), nn.Linear(hidden_dim, data_dim))

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        h = self.enc(x)
        mu, logvar = self.mu(h), self.logvar(h)
        z = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)
        return self.dec(z), mu, logvar


def run_ddpm_challenge(
    device: torch.device,
    epochs: int = 200,
    T: int = 200,
    seed: int = 42,
    fig_path: str = "./figures/fig4_challenge.png",
) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    torch.manual_seed(seed)
    data_np = make_swiss_roll_2d(4000, seed=seed)
    data = torch.from_numpy(data_np).to(device)
    ds_loader = torch.utils.data.DataLoader(data, batch_size=256, shuffle=True)

    schedule = make_beta_schedule(T=T)
    ddpm = NoiseMLP().to(device)
    train_ddpm_2d(ddpm, ds_loader, schedule, device, epochs=epochs, lr=2e-3)

    vae2d = ToyVAE2D().to(device)
    opt_v = torch.optim.Adam(vae2d.parameters(), lr=2e-3)
    for _ in range(epochs):
        vae2d.train()
        for xb in ds_loader:
            recon, mu, logvar = vae2d(xb)
            recon_l = F.mse_loss(recon, xb, reduction="sum") / xb.size(0)
            kl_l = -0.5 * torch.sum(1 + logvar - mu.pow(2) - logvar.exp(), dim=1).mean()
            loss = recon_l + 0.05 * kl_l
            opt_v.zero_grad()
            loss.backward()
            opt_v.step()

    ddpm.eval()
    vae2d.eval()

    if device.type == "cuda":
        torch.cuda.synchronize()
    t0 = time.perf_counter()
    ddpm_samples = p_sample_loop(ddpm, (1000, 2), schedule, device).cpu().numpy()
    if device.type == "cuda":
        torch.cuda.synchronize()
    t_ddpm_ms = (time.perf_counter() - t0) * 1000.0

    if device.type == "cuda":
        torch.cuda.synchronize()
    t1 = time.perf_counter()
    with torch.no_grad():
        vae_samples = vae2d.dec(torch.randn(1000, 4, device=device)).cpu().numpy()
    if device.type == "cuda":
        torch.cuda.synchronize()
    t_vae_ms = (time.perf_counter() - t1) * 1000.0

    ref = data_np[:1000]
    mmd_ddpm = compute_rbf_mmd(ref, ddpm_samples)
    mmd_vae = compute_rbf_mmd(ref, vae_samples)

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].scatter(ref[:, 0], ref[:, 1], s=8, alpha=0.6)
    axes[0].set_title("Real 2D Swiss Roll")
    axes[1].scatter(vae_samples[:, 0], vae_samples[:, 1], s=8, alpha=0.6, color="tab:orange")
    axes[1].set_title(f"2D VAE (MMD^2={mmd_vae:.4f}, {t_vae_ms:.1f}ms)")
    axes[2].scatter(ddpm_samples[:, 0], ddpm_samples[:, 1], s=8, alpha=0.6, color="tab:green")
    axes[2].set_title(f"2D DDPM (MMD^2={mmd_ddpm:.4f}, {t_ddpm_ms:.1f}ms)")
    for ax in axes:
        ax.set_xlim(-2.5, 2.5)
        ax.set_ylim(-2.5, 2.5)
        ax.grid(alpha=0.25)

    _ensure_parent_dir(fig_path)
    plt.tight_layout()
    plt.savefig(fig_path, dpi=150)
    plt.close(fig)

    metrics = {
        "mmd_ddpm": round(mmd_ddpm, 4),
        "mmd_vae": round(mmd_vae, 4),
        "sample_time_ddpm_ms": round(t_ddpm_ms, 2),
        "sample_time_vae_ms": round(t_vae_ms, 2),
    }
    print(f"[Extension DDPM] {metrics}")
    return metrics
