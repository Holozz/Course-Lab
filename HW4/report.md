# 项目四实验报告：面向专业场景的多模态感知与适配（CLIP / BLIP）

- **姓名**：填写姓名
- **学号**：填写学号
- **所选改进路线**：`WiSE-FT` / `Tip-Adapter` / `难负样本对比微调` / `BLIP 辅助` / 其他（写明）
- **运行设备与总耗时**：例如 RTX 3060 / 约 6 分钟

> **填写说明**：报告建议控制在 **2000 字以内**；定量指标请与 `outputs/metrics.json` 中的运行结果保持一致（测试集指标在提交后由教师与助教统一评估，此处填写验证集结果即可），并保留各级标题结构以便阅读与批改。

---

## 一、Few-Shot 适配基线对比与过拟合分析

### 1.1 双验证集定量对比表（来自 `outputs/metrics.json`）

| 方法 | `val_id_acc` | `val_ood_acc` | `val_composite` | 关键超参数 / Prompt 配置 |
| :--- | :---: | :---: | :---: | :--- |
| `zero_shot` | 填写 | 填写 | 填写 | `"a photo of a {cls}."` |
| `prompt_tuned` | 填写 | 填写 | 填写 | 简述模板 |
| `linear_probe` | 填写 | 填写 | 填写 | 最优 `weight_decay` |
| `finetune` | 填写 | 填写 | 填写 | 解冻层 / lr / epochs |
| `improved` | 填写 | 填写 | 填写 | 最优配置 |

### 1.2 L2 正则化与少样本过拟合分析（结合 `figures/fig1_method_comparison.png` 与 `figures/fig2_l2_overfitting.png`）
（分析 8-shot 下不同 `weight_decay` 对训练准确率、`val_id_acc` 与 `val_ood_acc` 之间差距的影响，呼应 `Lec5` 正则化原理。）

### 1.3 ID 提升与 OOD 退化的原因解释
（对比 `zero_shot`、`linear_probe` 与 `finetune` 在 `val` 和 `val_ood` 上的变化趋势，从预训练图文对齐空间偏移的角度解释为何过度拟合少样本会损害 OOD 泛化。）

---

## 二、CLIP 错误案例与原因分析（结合 `figures/fig3_error_analysis.png`）

### 2.1 最易混淆的类别对（至少 2 对，可参考 `metrics.json` 中 `top_confusions`）
- 类别对 1：例如 `A -> B`（混淆次数）
- 类别对 2：例如 `C -> D`（混淆次数）

### 2.2 典型错误样本分析（至少列出 5 个验证集错例 `image_id`）

| `image_id` | 真实类别 | 预测类别 | 视觉特征与错误原因猜想 |
| :--- | :--- | :--- | :--- |
| `val_xxxx` | | | |
| `val_xxxx` | | | |
| `val_xxxx` | | | |
| `val_xxxx` | | | |
| `val_xxxx` | | | |

### 2.3 结合 `Lec15` 的原因总结与改进思路
（分析预训练数据域差异、低分辨率卫星纹理、文本提示缺乏遥感语义描述等因素，并说明由此引出的后续改进思路。）

---

## 三、方法改进与消融实验

### 3.1 改进方法原理与代码实现对应
（简要写出核心公式与算法流程，并指明对应 `src/improve.py` 中的关键函数。）

### 3.2 控制变量消融实验表（与 `metrics.json["improved"]["ablation"]` 一致）

| 实验设置 | 改动变量 | `val_id_acc` | `val_ood_acc` | `val_composite` | 额外开销说明 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Baseline | - | 填写 | 填写 | 填写 | - |
| Ablation 1 | 填写 | 填写 | 填写 | 填写 | |
| Ablation 2 | 填写 | 填写 | 填写 | 填写 | |
| Final (`improved`) | 填写 | 填写 | 填写 | 填写 | |

### 3.3 局限性与计算开销分析
（例如仍然易混的类别、超参数对验证集的敏感度，或引入额外模型/检索缓存带来的显存与时延开销。）

---

## 四、AI 工具使用声明（必填）
（如实说明是否使用了 AI 工具辅助理解概念或调试代码，以及自己独立完成与验证的部分。）
