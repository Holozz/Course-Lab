"""项目三统一运行入口：运行 GMM-EM、beta-VAE 与可选拓展实验，导出 outputs/metrics.json 与 figures/。"""

from __future__ import annotations

import argparse
import json
import os
import sys
import numpy as np

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_ROOT = os.path.dirname(THIS_DIR)
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from gmm_em import GMMFromScratch, kmeans_baseline, plot_em_loglik, plot_gmm_vs_kmeans


def run_gmm_experiments(data_dir: str, fig_dir: str, seed: int = 42) -> dict:
    specs = [
        ("dataset1_standard", os.path.join(data_dir, "dataset1_standard.npz")),
        ("dataset2_anisotropic", os.path.join(data_dir, "dataset2_anisotropic.npz")),
        ("dataset3_singular", os.path.join(data_dir, "dataset3_singular.npz")),
    ]
    gmm_metrics: dict[str, dict] = {}
    plot_items = []
    for name, path in specs:
        d = np.load(path)
        X_train = d["X_train"]
        X_test = d["X_test"]
        k = int(d["n_components"])

        gmm = GMMFromScratch(n_components=k, max_iter=150, tol=1e-4, reg_covar=1e-6, random_state=seed)
        gmm.fit(X_train)
        gmm_pred = gmm.predict(X_test)
        test_avg_ll = gmm.score(X_test)
        hist = gmm.log_likelihood_history_
        monotone = all(hist[i + 1] >= hist[i] - 1e-6 for i in range(len(hist) - 1))

        _, km_pred, _ = kmeans_baseline(X_train, X_test, n_clusters=k, random_state=seed)
        gmm_metrics[name] = {
            "n_components": k,
            "n_iters": len(hist),
            "final_train_ll": round(float(hist[-1]), 4) if hist else None,
            "test_avg_ll": round(float(test_avg_ll), 4),
            "monotone": bool(monotone),
        }
        plot_items.append(
            {
                "name": name,
                "X_test": X_test,
                "kmeans_pred": km_pred,
                "gmm_pred": gmm_pred,
                "test_avg_ll": test_avg_ll,
                "ll_history": hist,
            }
        )
        print(f"[GMM {name}] {gmm_metrics[name]}")

    plot_gmm_vs_kmeans(plot_items, os.path.join(fig_dir, "fig1_gmm_vs_kmeans.png"))
    plot_em_loglik(plot_items, os.path.join(fig_dir, "fig2_em_loglik.png"))
    return gmm_metrics


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--challenge", choices=["none", "ddpm", "cvae"], default="none")
    parser.add_argument("--epochs", type=int, default=8)
    parser.add_argument("--ddpm-epochs", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--fast", action="store_true", help="调试用子集快速运行（正式提交前请勿开启）")
    parser.add_argument("--skip-gmm", action="store_true", help="调试时跳过 GMM-EM 实验")
    parser.add_argument("--skip-vae", action="store_true", help="调试时跳过 Fashion-MNIST VAE 实验")
    args = parser.parse_args()

    data_dir = os.path.join(PROJ_ROOT, "data")
    out_dir = os.path.join(PROJ_ROOT, "outputs")
    fig_dir = os.path.join(PROJ_ROOT, "figures")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    metrics: dict = {
        "seed": args.seed,
        "fast_mode": bool(args.fast),
        "challenge": args.challenge,
    }
    if not args.skip_gmm:
        metrics["gmm"] = run_gmm_experiments(data_dir, fig_dir, seed=args.seed)

    need_torch = (not args.skip_vae) or (args.challenge in {"ddpm", "cvae"})
    if need_torch:
        import torch

        device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"[Device] {device}")
        train_loader = test_loader = aux_clf = None

        if (not args.skip_vae) or (args.challenge == "cvae"):
            from vae import get_fashion_mnist_loaders, run_beta_ablation, train_eval_aux_classifier

            fmnist_dir = os.path.join(data_dir, "fashion_mnist")
            train_loader, test_loader = get_fashion_mnist_loaders(
                data_dir=fmnist_dir,
                batch_size=128,
                fast=args.fast,
            )
            clf_tag = "fast" if args.fast else "full"
            aux_clf = train_eval_aux_classifier(
                train_loader,
                test_loader,
                device=device,
                epochs=2 if args.fast else 3,
                seed=args.seed,
                cache_path=os.path.join(fmnist_dir, f"aux_fmnist_clf_{clf_tag}.pt"),
            )
            if not args.skip_vae:
                metrics["vae_beta"] = run_beta_ablation(
                    betas=[0.0, 1.0, 5.0],
                    train_loader=train_loader,
                    test_loader=test_loader,
                    aux_clf=aux_clf,
                    device=device,
                    epochs=args.epochs,
                    latent_dim=16,
                    seed=args.seed,
                    fig_path=os.path.join(fig_dir, "fig3_vae_beta_comparison.png"),
                )

        if args.challenge == "ddpm":
            from challenge_ddpm_2d import run_ddpm_challenge

            metrics["challenge_ddpm"] = run_ddpm_challenge(
                device=device,
                epochs=40 if args.fast else args.ddpm_epochs,
                T=200,
                seed=args.seed,
                fig_path=os.path.join(fig_dir, "fig4_challenge.png"),
            )
        elif args.challenge == "cvae":
            from challenge_cvae import run_cvae_challenge

            assert train_loader is not None and test_loader is not None and aux_clf is not None
            metrics["challenge_cvae"] = run_cvae_challenge(
                train_loader=train_loader,
                test_loader=test_loader,
                aux_clf=aux_clf,
                device=device,
                epochs=args.epochs,
                latent_dim=16,
                seed=args.seed,
                fig_path=os.path.join(fig_dir, "fig4_challenge.png"),
            )

    metrics_path = os.path.join(out_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"已保存全部指标到 {metrics_path}")


if __name__ == "__main__":
    main()
