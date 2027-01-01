# 项目三实验报告：概率隐变量模型与深度生成（GMM-EM 与 VAE）

- **姓名**：填写姓名
- **学号**：填写学号
- **选做拓展实验**：`none` / `ddpm` / `cvae`（保留一项）
- **运行设备与总耗时**：例如 RTX 3060 Laptop / 总耗时约 5 分钟

> **填写说明**：报告建议控制在 **2000 字以内**；定量指标请与 `outputs/metrics.json` 中的运行结果保持一致，并保留各级标题结构以便阅读与批改。

---

## 一、GMM-EM 实验与数值稳定分析

### 1.1 定量结果汇总（来自 `outputs/metrics.json` 中 `gmm` 字段）

| 数据集 | 迭代轮数 (`n_iters`) | 最终训练总对数似然 (`final_train_ll`) | 测试集平均对数似然 (`test_avg_ll`) | 单调性是否通过 (`monotone`) |
| :--- | :---: | :---: | :---: | :---: |
| `dataset1_standard` | 填写 | 填写 | 填写 | 是/否 |
| `dataset2_anisotropic` | 填写 | 填写 | 填写 | 是/否 |
| `dataset3_singular` | 填写 | 填写 | 填写 | 是/否 |

### 1.2 非球形簇对比分析（结合 `figures/fig1_gmm_vs_kmeans.png`）
（说明为什么 GMM 在 `dataset2_anisotropic` 测试集上明显优于 K-Means，从协方差矩阵建模、欧氏距离的球形簇假设以及软分配角度阐述。）

### 1.3 近奇异协方差与数值下溢分析（结合 `dataset3_singular` 与 `figures/fig2_em_loglik.png`）
（说明不加协方差正则化与 Log-Sum-Exp 时可能出现的奇异矩阵报错或指数下溢问题，并结合 `src/gmm_em.py` 中的实际实现阐述你采取的处理措施与原理。）

---

## 二、$\beta$-VAE 消融诊断

### 2.1 三组 $\beta$ 定量指标表（来自 `outputs/metrics.json` 中 `vae_beta` 字段）

| $\beta$ | 对应模型 | 测试重构损失 (`test_recon_loss`) | 测试 KL 散度 (`test_kl`) | 先验采样得分 (`prior_sample_score`) | 隐空间线性分类准确率 (`linear_probe_acc`) |
| :---: | :--- | :---: | :---: | :---: | :---: |
| `0.0` | 普通 AE | 填写 | 填写 | 填写 | 填写 |
| `1.0` | 标准 VAE | 填写 | 填写 | 填写 | 填写 |
| `5.0` | 强 KL $\beta$-VAE | 填写 | 填写 | 填写 | 填写 |

### 2.2 现象观察与理论解释（结合 `figures/fig3_vae_beta_comparison.png`）
1. **$\beta = 0.0$（普通 AE）为什么从先验 $z \sim \mathcal{N}(0, I)$ 采样生成效果较差？**
   （在此作答）
2. **$\beta = 5.0$ 时为什么可能出现后验坍缩（Posterior Collapse）或重构变模糊？**
   （结合 ELBO 目标函数 $\mathcal{L} = \text{Recon} + \beta \cdot D_{\text{KL}}(q(z|x)\|p(z))$ 解释。）
3. **结合 `linear_probe_acc` 总结重构清晰度、先验采样质量与隐空间表征能力之间的关系**：
   （在此作答）

---

## 三、拓展实验分析（未选做请写“未选做”）

### 3.1 定量结果汇总（来自 `outputs/metrics.json`）
- 若选 `ddpm`：填写 `mmd_ddpm`、`mmd_vae`、`sample_time_ddpm_ms`、`sample_time_vae_ms`。
- 若选 `cvae`：填写 `test_recon_loss`、`cond_gen_acc`。

### 3.2 核心实现与公式说明
（简要说明你在 `challenge_ddpm_2d.py` 或 `challenge_cvae.py` 中实现的关键公式或网络结构。）

### 3.3 结果对比与权衡分析（结合 `figures/fig4_challenge.png`）
（若选 `ddpm`，对比 2D VAE 与 DDPM 的分布拟合质量（$\text{MMD}^2$）与采样耗时差异，并解释原因；若选 `cvae`，结合 `cond_gen_acc` 分析类别可控性与常见混淆/模糊类别。）

---

## 四、AI 工具使用声明（必填）
（如实说明是否使用了 AI 工具辅助理解概念或调试代码，以及自己独立完成与验证的部分。）
