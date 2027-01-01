"""项目四 任务 3：自主方法改进与消融实验模块。

请在本文件中自行实现至少一种面向 EuroSAT 8-shot ID/OOD 权衡的改进策略，并在
val / val_ood 综合指标 val_composite = 0.6 * val_id_acc + 0.4 * val_ood_acc 上选优。

可选路线参考：
  - 路线 A（WiSE-FT）：在预训练权重 zs_model 与微调权重 ft_model 之间做线性插值
    theta(alpha) = (1 - alpha) * theta_zs + alpha * theta_ft，遍历 alpha 并仅在验证集选优
    （建议先在验证集选出 best_alpha，再对 test_id / test_ood 各推理一次，节省耗时）。
  - 路线 B（Tip-Adapter / Tip-Adapter-F）：基于 train_feats / train_labels 构建缓存相似度矩阵，
    与零样本 logits 融合。
  - 路线 C（难负样本 / 遥感数据增强微调）：针对误差分析中易混类别改进训练策略。
  - 路线 D（BLIP 辅助，可选）：利用 BLIP 生成细粒度文本描述增强 Prompt 或进行 ITM 重排序。

返回字典必须包含以下字段：
  {
      "method": str,                  # 例如 "WiSE-FT" / "Tip-Adapter"
      "val_id_acc": float,            # 最优配置在 val 上的准确率
      "val_ood_acc": float,           # 最优配置在 val_ood 上的准确率
      "val_composite": float,         # 0.6 * val_id_acc + 0.4 * val_ood_acc
      "test_id_pred": np.ndarray,     # 形状 (N_id,) 的整数预测类别
      "test_ood_pred": np.ndarray,    # 形状 (N_ood,) 的整数预测类别
      "ablation": [                   # 控制变量消融记录列表，需与 report.md 一致
          {"setting": "...", "val_id_acc": ..., "val_ood_acc": ..., "val_composite": ...},
      ],
      # 可选额外键，如 "best_alpha": 0.5
  }
"""

from __future__ import annotations

from typing import Any

import numpy as np


def run_improved_method(
    zs_model: Any,
    ft_model: Any,
    text_embs: np.ndarray,
    train_feats: np.ndarray,
    train_labels: np.ndarray,
    val_id_feats: np.ndarray,
    val_id_labels: np.ndarray,
    val_ood_feats: np.ndarray,
    val_ood_labels: np.ndarray,
    test_id_feats: np.ndarray,
    test_ood_feats: np.ndarray,
    preprocess: Any,
    data_root: str,
    device: str,
) -> dict[str, Any]:
    """请实现你的改进方法并按 docstring 约定返回结果（严禁使用测试集标签调参）。"""
    # TODO（任务 3）：实现你选择的方法改进与消融实验
    raise NotImplementedError("请在 src/improve.py 中完成 run_improved_method")
