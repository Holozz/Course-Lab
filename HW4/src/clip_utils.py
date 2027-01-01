"""项目四公共工具模块（已完整提供，学生无需修改）。

包含：
  - 清单 CSV 读取与预测 CSV 导出
  - OpenCLIP ViT-B-32 模型加载与图像特征缓存
  - 验证集对比柱状图、L2 正则化曲线、混淆矩阵与错误样本可视化
"""

from __future__ import annotations

import csv
import json
import os
import re
from typing import Any

import numpy as np
from PIL import Image


def _ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def sanitize_tag(text: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", text).strip("_")


def load_class_names(data_root: str) -> list[str]:
    with open(os.path.join(data_root, "class_names.json"), "r", encoding="utf-8") as f:
        return json.load(f)


def load_manifest(csv_path: str) -> list[dict[str, str]]:
    with open(csv_path, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_predictions(image_ids: list[str], pred_labels: np.ndarray | list[int], out_path: str) -> None:
    _ensure_parent_dir(out_path)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image_id", "pred_label"])
        for img_id, lbl in zip(image_ids, pred_labels):
            w.writerow([img_id, int(lbl)])


def load_openclip_model(model_name: str = "ViT-B-32", pretrained: str = "openai", device: str = "cpu"):
    import open_clip

    model, _, preprocess = open_clip.create_model_and_transforms(model_name, pretrained=pretrained)
    tokenizer = open_clip.get_tokenizer(model_name)
    model = model.to(device).eval()
    return model, preprocess, tokenizer


def extract_split_features(
    model: Any,
    preprocess: Any,
    data_root: str,
    split_name: str,
    cache_dir: str,
    device: str = "cpu",
    batch_size: int = 64,
    model_tag: str = "ViT-B-32_openai",
) -> tuple[np.ndarray, list[str], np.ndarray | None]:
    """提取并缓存指定数据划分的 L2 归一化图像特征（按模型名称区分缓存文件）。"""
    import torch

    os.makedirs(cache_dir, exist_ok=True)
    safe_tag = sanitize_tag(model_tag)
    cache_path = os.path.join(cache_dir, f"feats_{safe_tag}_{split_name}.npz")
    manifest = load_manifest(os.path.join(data_root, f"{split_name}_manifest.csv"))
    image_ids = [row["image_id"] for row in manifest]
    has_label = bool(manifest) and ("label" in manifest[0]) and manifest[0]["label"] != ""
    labels = np.array([int(row["label"]) for row in manifest], dtype=np.int64) if has_label else None

    if os.path.isfile(cache_path):
        d = np.load(cache_path, allow_pickle=False)
        return d["features"], d["image_ids"].tolist(), (d["labels"] if "labels" in d else None)

    feats_list = []
    model.eval()
    with torch.no_grad():
        for start in range(0, len(manifest), batch_size):
            batch_rows = manifest[start : start + batch_size]
            imgs = []
            for row in batch_rows:
                img = Image.open(os.path.join(data_root, row["rel_path"])).convert("RGB")
                imgs.append(preprocess(img))
            x = torch.stack(imgs, dim=0).to(device)
            f = model.encode_image(x)
            f = f / f.norm(dim=-1, keepdim=True).clamp(min=1e-8)
            feats_list.append(f.cpu().numpy().astype(np.float32))

    features = np.concatenate(feats_list, axis=0)
    save_dict: dict[str, Any] = {"features": features, "image_ids": np.array(image_ids)}
    if labels is not None:
        save_dict["labels"] = labels
    np.savez(cache_path, **save_dict)
    return features, image_ids, labels


def encode_text_prompts(
    model: Any,
    tokenizer: Any,
    class_names: list[str],
    templates: list[str],
    device: str = "cpu",
) -> np.ndarray:
    """编码多模板 Prompt 并对每类取平均后再 L2 归一化，返回 (C, D)。占位符支持 {cls}（兼容 {class}）。"""
    import torch

    pretty = [c.replace("_", " ") for c in class_names]
    readable = []
    for c in pretty:
        out = []
        for idx, ch in enumerate(c):
            if idx > 0 and ch.isupper() and c[idx - 1].islower():
                out.append(" ")
            out.append(ch.lower())
        readable.append("".join(out).strip())

    all_class_embs = []
    model.eval()
    with torch.no_grad():
        for cname in readable:
            texts = [tpl.replace("{class}", "{cls}").format(cls=cname) for tpl in templates]
            toks = tokenizer(texts).to(device)
            te = model.encode_text(toks)
            te = te / te.norm(dim=-1, keepdim=True).clamp(min=1e-8)
            ce = te.mean(dim=0)
            ce = ce / ce.norm().clamp(min=1e-8)
            all_class_embs.append(ce.cpu().numpy().astype(np.float32))
    return np.stack(all_class_embs, axis=0)


def plot_method_comparison(val_metrics: dict[str, dict[str, float]], out_path: str) -> None:
    """双柱对比图：同时展示各方法在 val (ID) 与 val_ood 上的准确率。"""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = list(val_metrics.keys())
    id_vals = [val_metrics[k]["val_id_acc"] for k in names]
    ood_vals = [val_metrics[k]["val_ood_acc"] for k in names]
    x = np.arange(len(names))
    w = 0.36

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    b1 = ax.bar(x - w / 2, id_vals, width=w, label="val (ID)", color="#2563eb")
    b2 = ax.bar(x + w / 2, ood_vals, width=w, label="val_ood (Shift)", color="#f97316")
    ax.set_xticks(x)
    ax.set_xticklabels(names)
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Validation Accuracy")
    ax.set_title("EuroSAT 8-Shot Method Comparison (ID vs OOD Validation)")
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    for b in list(b1) + list(b2):
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + 0.015, f"{h:.3f}", ha="center", va="bottom", fontsize=7.5)

    _ensure_parent_dir(out_path)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_l2_overfitting(sweep_records: list[dict], out_path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # 使用等距横坐标展示各组 weight_decay（包含 0.0）
    wds = [r["weight_decay"] for r in sweep_records]
    tr = [r["train_acc"] for r in sweep_records]
    va_id = [r["val_id_acc"] for r in sweep_records]
    va_ood = [r["val_ood_acc"] for r in sweep_records]
    labels = [f"{w:g}" for w in wds]
    x = np.arange(len(wds))

    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.plot(x, tr, marker="o", label="Train Acc (8-shot)")
    ax.plot(x, va_id, marker="s", label="Val ID Acc")
    ax.plot(x, va_ood, marker="^", label="Val OOD Acc")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_xlabel("L2 Weight Decay")
    ax.set_ylabel("Accuracy")
    ax.set_title("Effect of L2 Regularization on 8-Shot Linear Probing")
    ax.set_ylim(0, 1.08)
    ax.grid(alpha=0.3)
    ax.legend()

    _ensure_parent_dir(out_path)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_error_analysis(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    class_names: list[str],
    val_manifest: list[dict[str, str]],
    data_root: str,
    out_path: str,
) -> tuple[list[dict], list[dict]]:
    """绘制验证集混淆矩阵与代表性错误样本拼图。

    返回:
        (err_items, top_confusions)
    """
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec

    n_cls = len(class_names)
    cm = np.zeros((n_cls, n_cls), dtype=np.int64)
    for t, p in zip(y_true, y_pred):
        cm[int(t), int(p)] += 1

    # 统计前 5 对易混淆类别（非对角线）
    pairs = []
    for t in range(n_cls):
        for p in range(n_cls):
            if t != p and cm[t, p] > 0:
                pairs.append(
                    {
                        "true_class": class_names[t],
                        "pred_class": class_names[p],
                        "count": int(cm[t, p]),
                    }
                )
    pairs.sort(key=lambda d: d["count"], reverse=True)
    top_confusions = pairs[:5]

    # 按真实类别轮询抽取错误样本
    by_true: dict[int, list[int]] = {}
    for idx in np.where(y_true != y_pred)[0]:
        t = int(y_true[idx])
        by_true.setdefault(t, []).append(int(idx))
    chosen_indices: list[int] = []
    round_idx = 0
    while len(chosen_indices) < 12:
        added = False
        for t in sorted(by_true.keys()):
            if round_idx < len(by_true[t]):
                chosen_indices.append(by_true[t][round_idx])
                added = True
                if len(chosen_indices) >= 12:
                    break
        if not added:
            break
        round_idx += 1

    err_items = []
    for idx in chosen_indices:
        row = val_manifest[idx]
        err_items.append(
            {
                "image_id": row["image_id"],
                "true_class": class_names[int(y_true[idx])],
                "pred_class": class_names[int(y_pred[idx])],
                "rel_path": row["rel_path"],
            }
        )

    fig = plt.figure(figsize=(14.0, 5.8))
    gs = GridSpec(2, 8, figure=fig, width_ratios=[1, 1, 1, 1.15, 1, 1, 1, 1], wspace=0.28, hspace=0.45)

    ax_cm = fig.add_subplot(gs[:, :4])
    im = ax_cm.imshow(cm, cmap="Blues")
    ax_cm.set_xticks(range(n_cls))
    ax_cm.set_yticks(range(n_cls))
    ax_cm.set_xticklabels([c[:6] for c in class_names], rotation=45, ha="right", fontsize=8)
    ax_cm.set_yticklabels([c[:10] for c in class_names], fontsize=8)
    ax_cm.set_xlabel("Predicted")
    ax_cm.set_ylabel("True")
    ax_cm.set_title("Validation Confusion Matrix (ID, Zero-Shot)")
    vmax = max(int(cm.max()), 1)
    for t in range(n_cls):
        for p in range(n_cls):
            val = int(cm[t, p])
            if val > 0:
                ax_cm.text(
                    p, t, str(val),
                    ha="center", va="center",
                    fontsize=7,
                    color=("white" if val > 0.55 * vmax else "#1e293b"),
                )
    fig.colorbar(im, ax=ax_cm, fraction=0.042, pad=0.03)

    n_show = min(len(err_items), 8)
    for k in range(n_show):
        ax = fig.add_subplot(gs[k // 4, 4 + (k % 4)])
        it = err_items[k]
        img = Image.open(os.path.join(data_root, it["rel_path"])).convert("RGB")
        ax.imshow(img)
        ax.set_title(f"{it['image_id']}\nT:{it['true_class'][:6]} P:{it['pred_class'][:6]}", fontsize=7)
        ax.axis("off")

    _ensure_parent_dir(out_path)
    fig.subplots_adjust(left=0.08, right=0.98, top=0.90, bottom=0.14)
    plt.savefig(out_path, dpi=150)
    plt.close(fig)
    return err_items, top_confusions
