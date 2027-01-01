"""项目四 任务 1：手写 CLIP 对称 InfoNCE 对比损失（PyTorch）。

实现要求：
  1. 返回标量 Tensor，数值有限，并对大 logit_scale 做上界截断保护
  2. 满足图像-文本对称性与 Batch 置换不变性
  3. 与标准对称交叉熵定义一致，完美对齐样本的损失应低于随机对齐样本
  4. 对 image_features / text_features / logit_scale 均能正常回传梯度
"""

from __future__ import annotations

import math
import torch
import torch.nn.functional as F


def clip_contrastive_loss(
    image_features: torch.Tensor,
    text_features: torch.Tensor,
    logit_scale: torch.Tensor,
) -> torch.Tensor:
    """计算对称 InfoNCE（CLIP）对比损失。

    数学定义：
        1. 将 image_features、text_features 沿特征维做 L2 归一化；
        2. 温度缩放因子 s = exp(min(logit_scale, ln(100)))；
        3. 计算成对相似度矩阵 L = s * (I_hat @ T_hat^T)，对角线为正样本对；
        4. 返回 0.5 * (CE(L, target) + CE(L^T, target))，其中 target = [0, 1, ..., B-1]。

    参数:
        image_features: (B, D) 未必已归一化的图像特征
        text_features: (B, D) 未必已归一化的文本特征
        logit_scale: 标量 Tensor，对应 log(1/tau)
    返回:
        标量 Tensor
    """
    # TODO: 实现对称 InfoNCE 对比损失
    raise NotImplementedError("请完成 clip_contrastive_loss")
