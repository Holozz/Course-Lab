"""项目三 任务 2：手写 VAE 与 beta 消融实验（Fashion-MNIST，PyTorch）。

请完成标注 TODO 的两个核心函数：
  1. reparameterize(mu, logvar)
  2. vae_loss(recon_x, x, mu, logvar, beta=1.0)
其余网络骨架、训练、内置辅助分类器评估与可视化已提供。
"""

from __future__ import annotations

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def reparameterize(mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    """重参数化采样：z = mu + exp(0.5 * logvar) * eps, eps ~ N(0, I)。

    参数:
        mu: (B, latent_dim)
        logvar: (B, latent_dim)
    返回:
        z: (B, latent_dim)，需保持对 mu 与 logvar 的梯度通路
    """
    # TODO: 实现重参数化技巧（使用与 mu 同设备/dtype 的标准正态噪声）
    raise NotImplementedError("请完成 reparameterize")


def vae_loss(
    recon_x: torch.Tensor,
    x: torch.Tensor,
    mu: torch.Tensor,
    logvar: torch.Tensor,
    beta: float = 1.0,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """计算 beta-VAE 的平均每样本负 ELBO 损失：
        recon_loss = sum_pixels BCE(recon_x, x) 的 batch 平均
        kl_loss    = -0.5 * sum_z (1 + logvar - mu^2 - exp(logvar)) 的 batch 平均
        total_loss = recon_loss + beta * kl_loss

    参数:
        recon_x: (B, 1, 28, 28) 或 (B, 784)，取值范围 [0, 1]
        x: 与 recon_x 同形状，取值范围 [0, 1]
        mu: (B, latent_dim)
        logvar: (B, latent_dim)
        beta: KL 项权重（beta=0.0 时退化为普通 AE）
    提示:
        若 recon_x 与 x 为 4D 张量 (B, 1, 28, 28)，计算逐像素 BCE 后请先展平为 (B, -1)
        再沿像素维求和，或直接使用 F.binary_cross_entropy(..., reduction="sum") / x.size(0)。
    返回:
        (total_loss, recon_loss, kl_loss)，均为标量 Tensor
    """
    # TODO: 实现 recon_loss、解析 kl_loss 和 total_loss
    raise NotImplementedError("请完成 vae_loss")


class VAE(nn.Module):
    def __init__(self, latent_dim: int = 16, hidden_dim: int = 400) -> None:
        super().__init__()
        self.latent_dim = latent_dim
        self.fc1 = nn.Linear(28 * 28, hidden_dim)
        self.fc_mu = nn.Linear(hidden_dim, latent_dim)
        self.fc_logvar = nn.Linear(hidden_dim, latent_dim)
        self.fc3 = nn.Linear(latent_dim, hidden_dim)
        self.fc4 = nn.Linear(hidden_dim, 28 * 28)

    def encode(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        h = F.relu(self.fc1(x.view(x.size(0), -1)))
        return self.fc_mu(h), self.fc_logvar(h)

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        h = F.relu(self.fc3(z))
        return torch.sigmoid(self.fc4(h)).view(z.size(0), 1, 28, 28)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        mu, logvar = self.encode(x)
        z = reparameterize(mu, logvar)
        recon_x = self.decode(z)
        return recon_x, mu, logvar


class SmallClassifier(nn.Module):
    """用于评估 VAE 先验采样轻量 Inception Score（prior_sample_score）与 cVAE 条件生成准确率（cond_gen_acc）的轻量辅助分类器。"""

    def __init__(self, num_classes: int = 10) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(1, 16, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, 3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Flatten(),
            nn.Linear(32 * 7 * 7, 128),
            nn.ReLU(),
            nn.Linear(128, num_classes),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


def get_fashion_mnist_loaders(
    data_dir: str = "./data/fashion_mnist",
    batch_size: int = 128,
    fast: bool = False,
) -> tuple[DataLoader, DataLoader]:
    tfm = transforms.ToTensor()
    train_ds = datasets.FashionMNIST(root=data_dir, train=True, download=True, transform=tfm)
    test_ds = datasets.FashionMNIST(root=data_dir, train=False, download=True, transform=tfm)
    if fast:
        train_ds = Subset(train_ds, list(range(6000)))
        test_ds = Subset(test_ds, list(range(1500)))
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, num_workers=0)
    test_loader = DataLoader(test_ds, batch_size=batch_size, shuffle=False, num_workers=0)
    return train_loader, test_loader


def train_eval_aux_classifier(
    train_loader: DataLoader,
    test_loader: DataLoader,
    device: torch.device,
    epochs: int = 3,
    seed: int = 42,
    cache_path: str = "./data/fashion_mnist/aux_fmnist_clf_full.pt",
) -> SmallClassifier:
    clf = SmallClassifier().to(device)
    if os.path.exists(cache_path):
        clf.load_state_dict(torch.load(cache_path, map_location=device))
        clf.eval()
        return clf

    torch.manual_seed(seed)
    opt = torch.optim.Adam(clf.parameters(), lr=1e-3)
    for _ in range(epochs):
        clf.train()
        for x, y in train_loader:
            x, y = x.to(device), y.to(device)
            loss = F.cross_entropy(clf(x), y)
            opt.zero_grad()
            loss.backward()
            opt.step()

    clf.eval()
    correct, total = 0, 0
    with torch.no_grad():
        for x, y in test_loader:
            x, y = x.to(device), y.to(device)
            correct += int((clf(x).argmax(dim=1) == y).sum().item())
            total += int(y.size(0))
    print(f"[AuxClassifier] test_acc={correct / max(total, 1):.4f} cache={cache_path}")

    _ensure_parent_dir(cache_path)
    torch.save(clf.state_dict(), cache_path)
    return clf


@torch.no_grad()
def _extract_latents(model: VAE, loader: DataLoader, device: torch.device) -> tuple[torch.Tensor, torch.Tensor]:
    zs, ys = [], []
    model.eval()
    for x, y in loader:
        mu, _ = model.encode(x.to(device))
        zs.append(mu.cpu())
        ys.append(y)
    return torch.cat(zs, dim=0), torch.cat(ys, dim=0)


def _train_linear_probe(
    z_train: torch.Tensor,
    y_train: torch.Tensor,
    z_test: torch.Tensor,
    y_test: torch.Tensor,
    device: torch.device,
) -> float:
    probe = nn.Linear(z_train.size(1), 10).to(device)
    opt = torch.optim.Adam(probe.parameters(), lr=5e-2, weight_decay=1e-4)
    zt, yt = z_train.to(device), y_train.to(device)
    for _ in range(120):
        loss = F.cross_entropy(probe(zt), yt)
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        pred = probe(z_test.to(device)).argmax(dim=1).cpu()
        return float((pred == y_test).float().mean().item())


def run_beta_ablation(
    betas: list[float],
    train_loader: DataLoader,
    test_loader: DataLoader,
    aux_clf: SmallClassifier,
    device: torch.device,
    epochs: int = 8,
    latent_dim: int = 16,
    seed: int = 42,
    fig_path: str = "./figures/fig3_vae_beta_comparison.png",
) -> dict[str, dict]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    results: dict[str, dict] = {}
    vis_records = []

    for beta in betas:
        torch.manual_seed(seed)
        model = VAE(latent_dim=latent_dim).to(device)
        opt = torch.optim.Adam(model.parameters(), lr=1e-3)

        for _ in range(epochs):
            model.train()
            for x, _ in train_loader:
                x = x.to(device)
                recon, mu, logvar = model(x)
                loss, _, _ = vae_loss(recon, x, mu, logvar, beta=beta)
                opt.zero_grad()
                loss.backward()
                opt.step()

        model.eval()
        recon_sum, kl_sum, n_total = 0.0, 0.0, 0
        sample_x, sample_recon = None, None
        with torch.no_grad():
            for x, _ in test_loader:
                x = x.to(device)
                recon, mu, logvar = model(x)
                _, r_loss, k_loss = vae_loss(recon, x, mu, logvar, beta=beta)
                bs = x.size(0)
                recon_sum += float(r_loss.item()) * bs
                kl_sum += float(k_loss.item()) * bs
                n_total += bs
                if sample_x is None:
                    sample_x = x[:8].cpu()
                    sample_recon = recon[:8].cpu()

            z_prior = torch.randn(512, latent_dim, device=device)
            gen_imgs = model.decode(z_prior)
            probs = F.softmax(aux_clf(gen_imgs), dim=1).clamp(min=1e-8)
            py = probs.mean(dim=0, keepdim=True)
            kl_div = (probs * (probs.log() - py.log())).sum(dim=1)
            prior_sample_score = float(torch.exp(kl_div.mean()).item())
            prior_grid = gen_imgs[:8].cpu()

        z_tr, y_tr = _extract_latents(model, train_loader, device)
        z_te, y_te = _extract_latents(model, test_loader, device)
        probe_acc = _train_linear_probe(z_tr, y_tr, z_te, y_te, device)

        key = f"{float(beta):.1f}"
        results[key] = {
            "test_recon_loss": round(recon_sum / n_total, 4),
            "test_kl": round(kl_sum / n_total, 4),
            "prior_sample_score": round(prior_sample_score, 4),
            "linear_probe_acc": round(probe_acc, 4),
        }
        vis_records.append((key, sample_x, sample_recon, prior_grid, results[key]))
        print(f"[VAE beta={key}] {results[key]}")

    # 绘制原图、重构与先验采样对比图
    n_rows = len(vis_records)
    fig, axes = plt.subplots(n_rows * 2 + 1, 8, figsize=(10.5, 1.55 * (n_rows * 2 + 1)))
    orig = vis_records[0][1]
    for c in range(8):
        axes[0, c].imshow(orig[c, 0].numpy(), cmap="gray")
        axes[0, c].axis("off")
    axes[0, 0].text(0.0, 1.08, "Test Originals", transform=axes[0, 0].transAxes, ha="left", va="bottom", fontsize=9, fontweight="bold")

    for idx, (key, _, recon, prior, m) in enumerate(vis_records):
        r_rec = 1 + idx * 2
        r_gen = 2 + idx * 2
        for c in range(8):
            axes[r_rec, c].imshow(recon[c, 0].numpy(), cmap="gray")
            axes[r_rec, c].axis("off")
            axes[r_gen, c].imshow(prior[c, 0].numpy(), cmap="gray")
            axes[r_gen, c].axis("off")
        axes[r_rec, 0].text(
            0.0, 1.08,
            f"beta={key} Recon (BCE={m['test_recon_loss']:.1f}, KL={m['test_kl']:.1f})",
            transform=axes[r_rec, 0].transAxes, ha="left", va="bottom", fontsize=8.5,
        )
        axes[r_gen, 0].text(
            0.0, 1.08,
            f"beta={key} Prior Sample (IS={m['prior_sample_score']:.3f}, Probe={m['linear_probe_acc']:.3f})",
            transform=axes[r_gen, 0].transAxes, ha="left", va="bottom", fontsize=8.5,
        )

    _ensure_parent_dir(fig_path)
    fig.subplots_adjust(hspace=0.45, wspace=0.06, top=0.95, bottom=0.02, left=0.02, right=0.98)
    plt.savefig(fig_path, dpi=150)
    plt.close(fig)
    return results
