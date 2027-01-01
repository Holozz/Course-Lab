"""项目四统一运行入口：运行基线与改进方法，导出 outputs/ 与 figures/。"""

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np
import torch

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_ROOT = os.path.dirname(THIS_DIR)
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from baselines import (
    BASIC_TEMPLATES,
    REMOTE_SENSING_TEMPLATES,
    finetune_clip_last_block,
    predict_with_clip,
    run_zero_shot,
    train_linear_probe_sweep,
)
from clip_utils import (
    extract_split_features,
    load_class_names,
    load_manifest,
    load_openclip_model,
    plot_error_analysis,
    plot_l2_overfitting,
    plot_method_comparison,
    save_predictions,
)
from improve import run_improved_method


def _set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def _composite(id_acc: float, ood_acc: float) -> float:
    return round(0.6 * id_acc + 0.4 * ood_acc, 4)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=os.path.join(PROJ_ROOT, "data", "eurosat_split"))
    parser.add_argument("--model-name", default="ViT-B-32")
    parser.add_argument("--pretrained", default="openai")
    parser.add_argument("--ft-epochs", type=int, default=12)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--skip-improve", action="store_true", help="仅运行任务 1–2 基线")
    args = parser.parse_args()

    _set_seed(args.seed)
    out_dir = os.path.join(PROJ_ROOT, "outputs")
    fig_dir = os.path.join(PROJ_ROOT, "figures")
    cache_dir = os.path.join(PROJ_ROOT, ".cache", "feature_cache")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(fig_dir, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model_tag = f"{args.model_name}_{args.pretrained}"
    print(f"[Device] {device} | [Model] {model_tag}")
    class_names = load_class_names(args.data_root)
    model, preprocess, tokenizer = load_openclip_model(args.model_name, args.pretrained, device=device)

    tr_f, _, tr_y = extract_split_features(model, preprocess, args.data_root, "train_8shot", cache_dir, device, model_tag=model_tag)
    va_id_f, _, va_id_y = extract_split_features(model, preprocess, args.data_root, "val", cache_dir, device, model_tag=model_tag)
    va_ood_f, _, va_ood_y = extract_split_features(model, preprocess, args.data_root, "val_ood", cache_dir, device, model_tag=model_tag)
    id_f, id_ids, _ = extract_split_features(model, preprocess, args.data_root, "test_id", cache_dir, device, model_tag=model_tag)
    ood_f, ood_ids, _ = extract_split_features(model, preprocess, args.data_root, "test_ood", cache_dir, device, model_tag=model_tag)

    # 1. Zero-Shot（基础单模板）
    zs = run_zero_shot(
        model, tokenizer, class_names,
        va_id_f, va_id_y, va_ood_f, va_ood_y, id_f, ood_f,
        device, BASIC_TEMPLATES,
    )
    save_predictions(id_ids, zs["test_id_pred"], os.path.join(out_dir, "preds_zeroshot_id.csv"))
    save_predictions(ood_ids, zs["test_ood_pred"], os.path.join(out_dir, "preds_zeroshot_ood.csv"))
    print(f"[zero_shot] val_id={zs['val_id_acc']:.4f} val_ood={zs['val_ood_acc']:.4f} comp={zs['val_composite']:.4f}")

    # 2. Prompt Tuned
    pt = run_zero_shot(
        model, tokenizer, class_names,
        va_id_f, va_id_y, va_ood_f, va_ood_y, id_f, ood_f,
        device, REMOTE_SENSING_TEMPLATES,
    )
    print(f"[prompt_tuned] val_id={pt['val_id_acc']:.4f} val_ood={pt['val_ood_acc']:.4f} comp={pt['val_composite']:.4f}")

    # 3. Linear Probe + L2 扫描
    lp = train_linear_probe_sweep(
        tr_f, tr_y, va_id_f, va_id_y, va_ood_f, va_ood_y,
        len(class_names), device=device, seed=args.seed,
    )
    print(f"[linear_probe] best_wd={lp['weight_decay']} val_id={lp['val_id_acc']:.4f} val_ood={lp['val_ood_acc']:.4f}")
    plot_l2_overfitting(lp["sweep_records"], os.path.join(fig_dir, "fig2_l2_overfitting.png"))

    # 4. 轻量微调（调用手写对称 InfoNCE）
    ft_res = finetune_clip_last_block(
        model, preprocess, tokenizer, args.data_root, class_names, device=device,
        templates=REMOTE_SENSING_TEMPLATES, epochs=args.ft_epochs, seed=args.seed,
    )
    ft_va_id_pred, _ = predict_with_clip(ft_res["model"], preprocess, args.data_root, "val", ft_res["text_embs"], device)
    ft_va_ood_pred, _ = predict_with_clip(ft_res["model"], preprocess, args.data_root, "val_ood", ft_res["text_embs"], device)
    ft_id_acc = round(float(np.mean(ft_va_id_pred == va_id_y)), 4)
    ft_ood_acc = round(float(np.mean(ft_va_ood_pred == va_ood_y)), 4)
    ft_comp = _composite(ft_id_acc, ft_ood_acc)
    print(f"[finetune] val_id={ft_id_acc:.4f} val_ood={ft_ood_acc:.4f} comp={ft_comp:.4f}")

    # 5. 任务 3 改进方法
    val_compare = {
        "zero_shot": {"val_id_acc": zs["val_id_acc"], "val_ood_acc": zs["val_ood_acc"]},
        "prompt_tuned": {"val_id_acc": pt["val_id_acc"], "val_ood_acc": pt["val_ood_acc"]},
        "linear_probe": {"val_id_acc": lp["val_id_acc"], "val_ood_acc": lp["val_ood_acc"]},
        "finetune": {"val_id_acc": ft_id_acc, "val_ood_acc": ft_ood_acc},
    }
    improved_metrics: dict | None = None
    if not args.skip_improve:
        try:
            imp = run_improved_method(
                zs_model=model,
                ft_model=ft_res["model"],
                text_embs=ft_res["text_embs"],
                train_feats=tr_f,
                train_labels=tr_y,
                val_id_feats=va_id_f,
                val_id_labels=va_id_y,
                val_ood_feats=va_ood_f,
                val_ood_labels=va_ood_y,
                test_id_feats=id_f,
                test_ood_feats=ood_f,
                preprocess=preprocess,
                data_root=args.data_root,
                device=device,
            )
            save_predictions(id_ids, imp["test_id_pred"], os.path.join(out_dir, "preds_best_id.csv"))
            save_predictions(ood_ids, imp["test_ood_pred"], os.path.join(out_dir, "preds_best_ood.csv"))
            val_compare["improved"] = {"val_id_acc": imp["val_id_acc"], "val_ood_acc": imp["val_ood_acc"]}
            improved_metrics = {
                "method": imp["method"],
                "val_id_acc": imp["val_id_acc"],
                "val_ood_acc": imp["val_ood_acc"],
                "val_composite": imp.get("val_composite", _composite(imp["val_id_acc"], imp["val_ood_acc"])),
                "ablation": imp.get("ablation", []),
            }
            if "best_alpha" in imp:
                improved_metrics["best_alpha"] = imp["best_alpha"]
            print(f"[improved:{imp['method']}] val_id={imp['val_id_acc']:.4f} val_ood={imp['val_ood_acc']:.4f}")
        except NotImplementedError:
            print("[提示] src/improve.py 尚未实现，已跳过改进方法与 preds_best_*.csv 导出。")

    plot_method_comparison(val_compare, os.path.join(fig_dir, "fig1_method_comparison.png"))
    val_manifest = load_manifest(os.path.join(args.data_root, "val_manifest.csv"))
    err_samples, top_confusions = plot_error_analysis(
        va_id_y, zs["val_id_pred"], class_names, val_manifest, args.data_root,
        os.path.join(fig_dir, "fig3_error_analysis.png"),
    )

    metrics = {
        "model_name": args.model_name,
        "pretrained": args.pretrained,
        "seed": args.seed,
        "zero_shot": {
            "val_id_acc": zs["val_id_acc"],
            "val_ood_acc": zs["val_ood_acc"],
            "val_composite": zs["val_composite"],
        },
        "prompt_tuned": {
            "val_id_acc": pt["val_id_acc"],
            "val_ood_acc": pt["val_ood_acc"],
            "val_composite": pt["val_composite"],
            "num_templates": len(REMOTE_SENSING_TEMPLATES),
        },
        "linear_probe": {
            "val_id_acc": lp["val_id_acc"],
            "val_ood_acc": lp["val_ood_acc"],
            "val_composite": lp["val_composite"],
            "best_weight_decay": lp["weight_decay"],
            "sweep": lp["sweep_records"],
        },
        "finetune": {
            "val_id_acc": ft_id_acc,
            "val_ood_acc": ft_ood_acc,
            "val_composite": ft_comp,
            "epochs": args.ft_epochs,
        },
        "top_confusions": top_confusions,
        "sample_val_errors": err_samples[:8],
    }
    if improved_metrics is not None:
        metrics["improved"] = improved_metrics

    metrics_path = os.path.join(out_dir, "metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"已保存全部指标到 {metrics_path}")


if __name__ == "__main__":
    main()
