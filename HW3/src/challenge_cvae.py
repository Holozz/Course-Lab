"""项目三 拓展实验选项 ②：Fashion-MNIST 条件变分自编码器（cVAE）。

请完成 CVAE 类中标注 TODO 的 encode / decode / forward，实现按类别控制的图像生成。
"""

from __future__ import annotations

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader

from vae import SmallClassifier, reparameterize, vae_loss


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


class CVAE(nn.Module):
    def __init__(self, latent_dim: int = 16, num_classes: int = 10, hidden_dim: int = 400) -> None:
        super().__init__()
        self.latent_dim = latent_dim
        self.num_classes = num_classes
        self.fc1 = nn.Linear(28 * 28 + num_classes, hidden_dim)
        self.fc_mu = nn.Linear(hidden_dim, latent_dim)
        self.fc_logvar = nn.Linear(hidden_dim, latent_dim)
        self.fc3 = nn.Linear(latent_dim + num_classes, hidden_dim)
        self.fc4 = nn.Linear(hidden_dim, 28 * 28)

    def _onehot(self, y: torch.Tensor) -> torch.Tensor:
        return F.one_hot(y.long(), num_classes=self.num_classes).float()

    def encode(self, x: torch.Tensor, y: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """将 flatten 后的图像与 one-hot 标签拼接后编码为 (mu, logvar)。"""
        # TODO: 实现条件编码
        raise NotImplementedError("请完成 CVAE.encode")

    def decode(self, z: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
        """将隐变量 z 与 one-hot 标签拼接后解码为 (B, 1, 28, 28) 图像（取值 [0, 1]）。"""
        # TODO: 实现条件解码
        raise NotImplementedError("请完成 CVAE.decode")

    def forward(self, x: torch.Tensor, y: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        # TODO: 调用 encode -> reparameterize -> decode
        raise NotImplementedError("请完成 CVAE.forward")


def run_cvae_challenge(
    train_loader: DataLoader,
    test_loader: DataLoader,
    aux_clf: SmallClassifier,
    device: torch.device,
    epochs: int = 8,
    latent_dim: int = 16,
    seed: int = 42,
    fig_path: str = "./figures/fig4_challenge.png",
) -> dict:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    torch.manual_seed(seed)
    model = CVAE(latent_dim=latent_dim, num_classes=10).to(device)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)

    for _ in range(epochs):
        model.train()
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            recon, mu, logvar = model(x, y)
            loss, _, _ = vae_loss(recon, x, mu, logvar, beta=1.0)
            opt.zero_grad()
            loss.backward()
            opt.step()

    model.eval()
    recon_sum, n_total = 0.0, 0
    with torch.no_grad():
        for x, y in test_loader:
            x, y = x.to(device), y.to(device)
            recon, mu, logvar = model(x, y)
            _, r_loss, _ = vae_loss(recon, x, mu, logvar, beta=1.0)
            recon_sum += float(r_loss.item()) * x.size(0)
            n_total += x.size(0)

        # 条件生成评估：每类生成 50 张
        labels_eval = torch.arange(10, device=device).repeat_interleave(50)
        z_eval = torch.randn(labels_eval.size(0), latent_dim, device=device)
        gen_eval = model.decode(z_eval, labels_eval)
        preds = aux_clf(gen_eval).argmax(dim=1)
        cond_gen_acc = float((preds == labels_eval).float().mean().item())

        # 绘制 10 类 × 8 张条件生成结果网格
        fig, axes = plt.subplots(10, 8, figsize=(9.2, 10.8))
        for cls in range(10):
            yc = torch.full((8,), cls, dtype=torch.long, device=device)
            zc = torch.randn(8, latent_dim, device=device)
            imgs = model.decode(zc, yc).cpu()
            for col in range(8):
                axes[cls, col].imshow(imgs[col, 0].numpy(), cmap="gray")
                axes[cls, col].axis("off")
            axes[cls, 0].text(
                -0.18, 0.5, f"C{cls}",
                transform=axes[cls, 0].transAxes,
                va="center", ha="right", fontsize=9, fontweight="bold",
            )
        fig.suptitle(f"cVAE Conditional Generation (Aux Clf Acc = {cond_gen_acc:.3f})", fontsize=11)

    _ensure_parent_dir(fig_path)
    plt.tight_layout(rect=[0.04, 0.0, 1.0, 0.96])
    plt.savefig(fig_path, dpi=150)
    plt.close(fig)

    metrics = {
        "test_recon_loss": round(recon_sum / n_total, 4),
        "cond_gen_acc": round(cond_gen_acc, 4),
    }
    print(f"[Extension cVAE] {metrics}")
    return metrics
