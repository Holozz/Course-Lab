"""项目四 任务 2：四种 Few-Shot 适配基线。

包含：
  1. zero_shot      : 基础单模板 Zero-Shot CLIP（已实现）
  2. prompt_tuned   : 遥感多模板 Prompt Ensemble（请自行设计 REMOTE_SENSING_TEMPLATES）
  3. linear_probe   : L2 正则化扫描（请补全内部线性分类器优化循环）
  4. finetune       : 轻量对比微调（仅解冻视觉末端 resblocks[-1]、ln_post 与 visual.proj；
                      使用无重复类别采样器 UniqueClassBatchSampler 避免同类别假负样本冲突，
                      直接调用任务 1 实现的 clip_contrastive_loss）
"""

from __future__ import annotations

import copy
import os
from typing import Any, Iterator

import numpy as np
from PIL import Image
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset, Sampler

from clip_loss import clip_contrastive_loss
from clip_utils import encode_text_prompts, load_manifest


BASIC_TEMPLATES = ["a photo of a {cls}."]

# TODO（任务 2）：请结合 EuroSAT 卫星航拍地物特征设计多模板 Prompt（占位符统一用 {cls}），
# 可补充不同视角、成像语义或类别上下文描述，对比其相对 BASIC_TEMPLATES 的收益。
REMOTE_SENSING_TEMPLATES = [
    "a photo of a {cls}.",
]


def _composite(id_acc: float, ood_acc: float) -> float:
    return round(0.6 * id_acc + 0.4 * ood_acc, 4)


def run_zero_shot(
    model: Any,
    tokenizer: Any,
    class_names: list[str],
    val_id_feats: np.ndarray,
    val_id_labels: np.ndarray,
    val_ood_feats: np.ndarray,
    val_ood_labels: np.ndarray,
    test_id_feats: np.ndarray,
    test_ood_feats: np.ndarray,
    device: str,
    templates: list[str],
) -> dict[str, Any]:
    text_embs = encode_text_prompts(model, tokenizer, class_names, templates, device=device)  # (C, D)
    val_id_pred = np.argmax(val_id_feats @ text_embs.T, axis=1)
    val_ood_pred = np.argmax(val_ood_feats @ text_embs.T, axis=1)
    id_pred = np.argmax(test_id_feats @ text_embs.T, axis=1)
    ood_pred = np.argmax(test_ood_feats @ text_embs.T, axis=1)
    val_id_acc = round(float(np.mean(val_id_pred == val_id_labels)), 4)
    val_ood_acc = round(float(np.mean(val_ood_pred == val_ood_labels)), 4)
    return {
        "val_id_acc": val_id_acc,
        "val_ood_acc": val_ood_acc,
        "val_composite": _composite(val_id_acc, val_ood_acc),
        "val_id_pred": val_id_pred,
        "val_ood_pred": val_ood_pred,
        "test_id_pred": id_pred,
        "test_ood_pred": ood_pred,
        "text_embs": text_embs,
    }


def train_linear_probe_sweep(
    train_feats: np.ndarray,
    train_labels: np.ndarray,
    val_id_feats: np.ndarray,
    val_id_labels: np.ndarray,
    val_ood_feats: np.ndarray,
    val_ood_labels: np.ndarray,
    num_classes: int,
    device: str,
    weight_decays: list[float] | None = None,
    seed: int = 42,
) -> dict[str, Any]:
    """扫描多组 L2 weight_decay，记录 train_acc、val_id_acc 与 val_ood_acc 以分析少样本过拟合。"""
    if weight_decays is None:
        weight_decays = [0.0, 1e-2, 1e-1, 1.0, 5.0, 10.0]

    x_tr = torch.from_numpy(train_feats).to(device)
    y_tr = torch.from_numpy(train_labels).long().to(device)
    x_va_id = torch.from_numpy(val_id_feats).to(device)
    x_va_ood = torch.from_numpy(val_ood_feats).to(device)

    best: dict[str, Any] = {"val_composite": -1.0}
    records = []

    for wd in weight_decays:
        torch.manual_seed(seed)
        clf = nn.Linear(train_feats.shape[1], num_classes).to(device)
        # TODO（任务 2）：请使用带 weight_decay=wd 的优化器（如 AdamW(lr=5e-2, weight_decay=wd)）
        #       在 (x_tr, y_tr) 上训练 clf（交叉熵损失，建议迭代 300 步左右）。
        raise NotImplementedError("请完成 train_linear_probe_sweep 中的线性分类头训练循环")

        with torch.no_grad():
            tr_acc = round(float((clf(x_tr).argmax(dim=1) == y_tr).float().mean().item()), 4)
            va_id_pred = clf(x_va_id).argmax(dim=1).cpu().numpy()
            va_ood_pred = clf(x_va_ood).argmax(dim=1).cpu().numpy()
            va_id_acc = round(float(np.mean(va_id_pred == val_id_labels)), 4)
            va_ood_acc = round(float(np.mean(va_ood_pred == val_ood_labels)), 4)
            va_comp = _composite(va_id_acc, va_ood_acc)

        rec = {
            "weight_decay": wd,
            "train_acc": tr_acc,
            "val_id_acc": va_id_acc,
            "val_ood_acc": va_ood_acc,
            "val_composite": va_comp,
        }
        records.append(rec)
        if va_comp > best["val_composite"]:
            best = dict(rec)
            best["state_dict"] = {k: v.cpu().clone() for k, v in clf.state_dict().items()}

    best["sweep_records"] = records
    return best


class _ManifestImageDataset(Dataset):
    def __init__(self, data_root: str, manifest_csv: str, preprocess: Any) -> None:
        self.data_root = data_root
        self.rows = load_manifest(manifest_csv)
        self.preprocess = preprocess

    def __len__(self) -> int:
        return len(self.rows)

    def __getitem__(self, idx: int):
        row = self.rows[idx]
        img = Image.open(os.path.join(self.data_root, row["rel_path"])).convert("RGB")
        x = self.preprocess(img)
        y = int(row["label"]) if "label" in row and row["label"] != "" else -1
        return x, y


class UniqueClassBatchSampler(Sampler[list[int]]):
    """每批按类别各随机抽取 1 张样本，保证 batch 内无重复类别，消除 InfoNCE 中的同类别假负样本。"""

    def __init__(self, labels: list[int], seed: int = 42) -> None:
        self.by_class: dict[int, list[int]] = {}
        for idx, y in enumerate(labels):
            self.by_class.setdefault(int(y), []).append(idx)
        self.num_batches = min(len(v) for v in self.by_class.values())
        self.seed = seed
        self.epoch = 0

    def __len__(self) -> int:
        return self.num_batches

    def __iter__(self) -> Iterator[list[int]]:
        rng = np.random.default_rng(self.seed + self.epoch)
        self.epoch += 1
        shuffled = {c: rng.permutation(idxs).tolist() for c, idxs in self.by_class.items()}
        classes = sorted(shuffled.keys())
        for b in range(self.num_batches):
            yield [shuffled[c][b] for c in classes]


def finetune_clip_last_block(
    model: Any,
    preprocess: Any,
    tokenizer: Any,
    data_root: str,
    class_names: list[str],
    device: str,
    templates: list[str],
    epochs: int = 12,
    lr: float = 1e-4,
    seed: int = 42,
) -> dict[str, Any]:
    """轻量对比微调：解冻视觉编码器最后一层 resblocks[-1]、ln_post 与 visual.proj，
    并保持 logit_scale 冻结以稳定少样本训练。

    说明：使用 UniqueClassBatchSampler 保证每个 batch 内的 10 张图像分属 10 个不同类别，
    避免同类别假负样本冲突，从而可直接调用对称 clip_contrastive_loss。
    """
    torch.manual_seed(seed)
    ft_model = copy.deepcopy(model).to(device)
    for p in ft_model.parameters():
        p.requires_grad = False

    unfrozen = []
    if hasattr(ft_model, "visual") and hasattr(ft_model.visual, "transformer"):
        for p in ft_model.visual.transformer.resblocks[-1].parameters():
            p.requires_grad = True
            unfrozen.append(p)
        if hasattr(ft_model.visual, "ln_post"):
            for p in ft_model.visual.ln_post.parameters():
                p.requires_grad = True
                unfrozen.append(p)
        if hasattr(ft_model.visual, "proj") and isinstance(ft_model.visual.proj, nn.Parameter):
            ft_model.visual.proj.requires_grad = True
            unfrozen.append(ft_model.visual.proj)
    if not unfrozen:
        for p in list(ft_model.parameters())[-4:]:
            p.requires_grad = True
            unfrozen.append(p)

    text_embs_np = encode_text_prompts(ft_model, tokenizer, class_names, templates, device=device)
    text_embs = torch.from_numpy(text_embs_np).to(device)

    train_csv = os.path.join(data_root, "train_8shot_manifest.csv")
    train_ds = _ManifestImageDataset(data_root, train_csv, preprocess)
    train_labels = [int(r["label"]) for r in train_ds.rows]
    sampler = UniqueClassBatchSampler(train_labels, seed=seed)
    train_loader = DataLoader(train_ds, batch_sampler=sampler, num_workers=0)
    opt = torch.optim.AdamW(unfrozen, lr=lr, weight_decay=1e-2)

    for _ in range(epochs):
        ft_model.train()
        for xb, yb in train_loader:
            xb = xb.to(device)
            yb = yb.to(device)
            img_f = ft_model.encode_image(xb)
            txt_f = text_embs[yb]
            loss = clip_contrastive_loss(img_f, txt_f, ft_model.logit_scale)
            opt.zero_grad()
            loss.backward()
            opt.step()

    ft_model.eval()
    return {"model": ft_model, "text_embs": text_embs_np}


@torch.no_grad()
def predict_with_clip(
    model: Any,
    preprocess: Any,
    data_root: str,
    split_name: str,
    text_embs: np.ndarray,
    device: str,
    batch_size: int = 64,
) -> tuple[np.ndarray, np.ndarray | None]:
    ds = _ManifestImageDataset(data_root, os.path.join(data_root, f"{split_name}_manifest.csv"), preprocess)
    loader = DataLoader(ds, batch_size=batch_size, shuffle=False, num_workers=0)
    te = torch.from_numpy(text_embs).to(device)
    preds, labels = [], []
    model.eval()
    for xb, yb in loader:
        img_f = model.encode_image(xb.to(device))
        img_f = img_f / img_f.norm(dim=-1, keepdim=True).clamp(min=1e-8)
        p = (img_f @ te.T).argmax(dim=1).cpu().numpy()
        preds.append(p)
        labels.append(yb.numpy())
    pred_arr = np.concatenate(preds, axis=0)
    lbl_arr = np.concatenate(labels, axis=0)
    return pred_arr, (None if (lbl_arr < 0).all() else lbl_arr)
