# 项目四实验指导书：面向专业场景的多模态感知与适配（CLIP / BLIP）

- **课程**：中山大学《机器学习与数据挖掘》（期末综合项目）
- **总分**：14.0 分（其中代码与结果评测 8.0 分，实验报告分析 6.0 分）
- **建议周期**：第 3–4 周（约 16–18 天；基础完成约 9–11 小时，含完整改进探索约 14–18 小时）
- **对应课件**：`Lec13-视觉表示学习`、`Lec14-文本表示与理解`、`Lec15-多模态感知与理解-ViT-CLIP-BLIP`（综合应用 `Lec5` 过拟合与正则化、`Lec8` 训练与调优）

---

## 一、实验背景与任务定义

在 `Lec15` 中我们讨论了 CLIP 的适用边界：它在常规自然图像上具有较强的零样本识别能力，但在卫星遥感、医学病理、物体计数等专业分布上表现相对较弱。本项目选用轻量的 **EuroSAT 10 类卫星图像基准**，在以下两个设定下开展实验：

1. **Few-Shot 少样本适配**：每类仅提供 8 张训练图像（`train_8shot`，共 80 张），模型容易发生过拟合。
2. **分布内（ID）与分布外（OOD）双集评估**：
   - 公开验证集同时包含同分布 `val` 与轻中度遥感域偏移 `val_ood`（均带标签），供大家分析过拟合、ID/OOD 泛化权衡并选择超参数。
   - 测试集包含无标签的 `test_id` 与 `test_ood`（两集样本互不相交，且 `test_ood` 使用未见的退化参数组合）。最终导出预测文件，提交后由教师与助教统一计算测试集综合指标：
     $$\text{Composite} = 0.6 \times \text{Acc}_{\text{ID}} + 0.4 \times \text{Acc}_{\text{OOD}}$$

> **说明**：在少样本设定下，过度微调虽然容易提高同分布（ID）准确率，但往往会损害分布外（OOD）泛化能力。实验设计与选模过程应同时关注 `val_id_acc` 与 `val_ood_acc`。

---

## 二、目录结构与环境准备

```text
student_release/
├── README_项目四实验指导书.md
├── requirements.txt
├── report.md                         # 报告模板（Markdown 格式，建议 2000 字以内）
├── data/
│   └── eurosat_split/                # 统一打包的数据划分（约 12 MB）
│       ├── class_names.json
│       ├── train_8shot_manifest.csv  # image_id,rel_path,label,class_name
│       ├── val_manifest.csv          # 同分布验证集（带标签）
│       ├── val_ood_manifest.csv      # 偏移验证集（带标签）
│       ├── test_id_manifest.csv      # 无标签同分布测试集
│       ├── test_ood_manifest.csv     # 无标签偏移测试集
│       └── images/
└── src/
    ├── clip_loss.py                  # 任务 1：手写对称 InfoNCE 对比损失
    ├── clip_utils.py                 # 已提供：模型加载、特征缓存、评估与绘图工具
    ├── baselines.py                  # 任务 2：Zero-Shot / Prompt / Linear Probe / 轻量微调
    ├── improve.py                    # 任务 3：自主方法改进与消融实验
    └── run_all.py                    # 统一运行入口，自动导出 outputs/ 与 figures/
```

安装依赖：
```bash
pip install -r requirements.txt
```

> **环境与运行提示**：
> - **GPU / CPU 耗时**：默认使用 `OpenCLIP ViT-B-32`（`openai` 预训练权重，显存占用 `< 3GB`）。Windows 上若直接 `pip install torch` 可能默认安装 CPU 版本，有独立显卡的同学建议先按 PyTorch 官网命令安装对应 CUDA 版本。特征缓存会保存在项目根目录的 `.cache/feature_cache/`（不会写入 `outputs/`）；纯 CPU 完整跑完一次实验约需 10–25 分钟（推荐优先使用独立显卡或 Colab GPU，通常在 2 分钟以内）。
> - **离线权重与镜像说明**：若校园网下载 OpenCLIP 预训练权重超时，可尝试配置环境变量（如 `HF_ENDPOINT=https://hf-mirror.com`），或使用 `--pretrained /本地权重路径` 指定课程平台提供的离线权重文件。

---

## 三、实验任务与实现要求

### 任务 1：手写对称 InfoNCE 对比损失（对应评测 2.0 分）
打开 `src/clip_loss.py`，完成 `clip_contrastive_loss(image_features, text_features, logit_scale)`：
- **输入**：图像特征 `image_features` `(B, D)`、文本特征 `text_features` `(B, D)`、标量温度参数 `logit_scale`（即 $\log(1/\tau)$）。
- **要求**：对特征进行 L2 归一化，按 CLIP 规范将 `logit_scale` 截断上界至 $\ln(100)$ 后计算缩放相似度矩阵，并分别沿图像→文本与文本→图像方向计算交叉熵损失后取平均，返回标量 Tensor。
- 评测将检查输出形状与数值有限性、图像-文本对称性与 Batch 置换不变性、与标准实现的数值一致性（误差 `< 1e-4`）、大 `logit_scale` 截断保护以及对三个输入张量的梯度回传。

### 任务 2：Few-Shot 四种适配基线对比与过拟合分析（对应评测 1.0 分 + 图表部分，报告分析 2.0 分）
打开 `src/baselines.py`，完善并运行以下 4 种基线方法（均基于 `OpenCLIP ViT-B-32`）：
1. **`zero_shot`**：基础单模板 `"a photo of a {cls}."`（同时导出 `outputs/preds_zeroshot_id.csv` 与 `outputs/preds_zeroshot_ood.csv`）。
2. **`prompt_tuned`**：在 `REMOTE_SENSING_TEMPLATES` 中设计面向卫星航拍场景的多模板 Prompt 集合（模板占位符统一使用 **`{cls}`**）。
3. **`linear_probe`**：冻结视觉编码器，在 `train_8shot` 特征上实现带 L2 正则化（`weight_decay`）的线性分类头训练循环，扫描至少 4 组 `weight_decay`（模板默认提供 `[0.0, 1e-2, 1e-1, 1.0, 5.0, 10.0]`），导出 `figures/fig2_l2_overfitting.png`。
4. **`finetune`**：轻量端到端对比微调（仅解冻视觉编码器最后一个 Transformer Block、`ln_post` 和 `visual.proj`；模板已内置无重复类别 `UniqueClassBatchSampler`，确保每个 batch 中同类最多出现 1 次，避免同类别假负样本冲突，直接调用任务 1 实现的 `clip_contrastive_loss`）。

运行后会同时在 `val` 与 `val_ood` 上评估上述方法，生成双柱对比图 `figures/fig1_method_comparison.png`。

### 任务 3：错误原因分析与方法改进（对应评测 4.0 分 + 图表部分，报告分析 4.0 分）
1. **错误原因分析（报告分析 1.5 分）**：`run_all.py` 会基于验证集导出 `figures/fig3_error_analysis.png`（带计数标注的混淆矩阵 + 跨类别抽样的典型错例拼图），并在 `outputs/metrics.json` 中记录 `top_confusions` 与 `sample_val_errors`。请在报告中列出最易混淆类别对及至少 5 个验证集错例 `image_id`，结合 `Lec15` 理论分析原因。
2. **自主方法改进（`src/improve.py`，评测阶梯 4.0 分，报告分析 2.5 分）**：请在 `run_improved_method` 中自行实现至少一种改进策略，并基于综合验证指标 `val_composite = 0.6 * val_id_acc + 0.4 * val_ood_acc` 选择最优配置：
   - **路线 A：WiSE-FT（权重空间集成）** —— 对预训练模型与微调模型权重进行线性插值 $\theta(\alpha) = (1-\alpha)\theta_{\text{zero}} + \alpha\theta_{\text{ft}}$，在双验证集上搜索 $\alpha$ 以平衡 ID 与 OOD 表现。
   - **路线 B：Tip-Adapter / Tip-Adapter-F** —— 基于 `train_8shot` 缓存视觉特征构建键值检索适配器，与零样本 logits 融合。
   - **路线 C：难负样本/遥感数据增强微调** —— 针对混淆类别构造难负样本或加入遥感适配数据增强（旋转/色彩抖动/防过拟合）。
   - **路线 D（可选拓展）：BLIP 辅助** —— 利用 BLIP 生成细粒度图像描述辅助 Prompt 构建，或用 BLIP-ITM 对 Top-K 候选做重排序。

   在 `metrics["improved"]["ablation"]` 中建议采用统一结构：
   ```json
   [
     {"setting": "alpha=0.0", "val_id_acc": 0.48, "val_ood_acc": 0.40, "val_composite": 0.448},
     {"setting": "alpha=0.5", "val_id_acc": 0.72, "val_ood_acc": 0.61, "val_composite": 0.676}
   ]
   ```
   最终最优模型的测试集预测会自动保存至 `outputs/preds_best_id.csv` 与 `outputs/preds_best_ood.csv`。

---

## 四、运行命令与学术规范

```bash
# 完整运行（包含 improve.py）
python src/run_all.py

# 仅调试任务 1–2 基线时可加：
python src/run_all.py --skip-improve
```

**学术规范与注意事项**：
- 严禁以任何形式获取、推测或硬编码测试集标签，所有超参数（L2 权重、插值系数 $\alpha$、Prompt 模板等）只能在 `train_8shot`、`val` 与 `val_ood` 上确定；一经发现违规行为，本次实验计 0 分。
- 报告中的实验数据、图表与方法描述须由本人代码实际运行生成并与 `outputs/metrics.json`、`src/` 保持一致。

---

## 五、评分标准与等级划分

### 代码与结果评测（8.0 分）
| 归属 | 评测项 | 分值 | 判定说明 |
| :--- | :--- | :---: | :--- |
| 任务 1 | 手写对称 InfoNCE 4 项单元测试 | 2.0 | 输出形状(0.5) / 对称性与置换不变性(0.5) / 数值精度与温度截断(0.5) / 梯度回传(0.5) |
| 任务 2 | 基线完整性与 Zero-Shot ID 基准检查 | 1.0 | `metrics.json` 含 4 种基线方法的合法 `val_id_acc`/`val_ood_acc`，且 Zero-Shot ID 达合理下限（≥ 0.20） |
| 图表 | 必做可视化图像（任务 2 的 `fig1`/`fig2` 与任务 3 的 `fig3`） | 1.0 | 按要求生成并提交 `fig1`、`fig2`、`fig3` 三张清晰的实验结果图（按实际提交张数折算） |
| 任务 3 | 隐藏双集综合指标（`0.6*ID + 0.4*OOD`） | 4.0 | 按实测综合指标与 OOD 下限分档给分（见下表） |

**测试集综合指标参考档位**：
- `Composite >= 0.72` 且 `OOD >= 0.58`：4.0 分
- `Composite >= 0.66` 且 `OOD >= 0.52`：3.2 分
- `Composite >= 0.60` 且 `OOD >= 0.45`：2.5 分
- `Composite >= 0.50`：1.5 分
- `Composite >= 0.30`：0.5 分
- 低于 `0.30`：0.0 分

### 实验报告分析（6.0 分）
- **Few-Shot 适配与 ID/OOD 对比（2.0 分）**：指标一致（0.5）、`fig1`/`fig2` 清晰完整（0.5）、L2 正则与过拟合分析（0.5）、结合 `val`/`val_ood` 解释微调引起的表示偏移（0.5）。
- **CLIP 错误案例与原因分析（1.5 分）**：`fig3` 图像清晰完整（0.5）、具体混淆类对与 ≥5 个错例 ID 分析（0.5）、结合 `Lec15` 的原因总结与改进思路（0.5）。
- **方法改进与消融实验（2.5 分）**：`improve.py` 真实实现（0.5）、原理与代码一致（0.5）、控制变量消融表（0.5）、验证集对比及相对基线的真实提升（0.5）、局限性与计算开销分析（0.5）。

### 等级参考区间（总分 14.0 分）
- **A**：`[12.6, 14.0]`（InfoNCE 通过、测试集综合指标优秀、错误分析深入且改进消融完整）
- **B**：`[10.5, 12.6)`（基线对比与过拟合分析完整，有明确的问题分析与一定改进效果）
- **C**：`[8.4, 10.5)`（跑通基础流程与 InfoNCE，但 OOD 泛化不足或分析不够深入）
- **D**：`[0, 8.4)`（核心测试失败、预测文件缺失/不规范、未达基线或违反学术规范）

---

## 六、提交规范

请打包为 **`学号_姓名.zip`**。注意**不要**打包 `data/`、`.cache/`、`src/__pycache__/` 以及任何模型权重文件：

```text
学号_姓名/
├── src/
│   ├── clip_loss.py
│   ├── clip_utils.py
│   ├── baselines.py
│   ├── improve.py
│   └── run_all.py
├── outputs/
│   ├── metrics.json
│   ├── preds_zeroshot_id.csv
│   ├── preds_zeroshot_ood.csv
│   ├── preds_best_id.csv
│   └── preds_best_ood.csv
├── figures/
│   ├── fig1_method_comparison.png
│   ├── fig2_l2_overfitting.png
│   └── fig3_error_analysis.png
└── report.md
```
