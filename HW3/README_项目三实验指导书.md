# 项目三实验指导书：概率隐变量模型与深度生成（GMM-EM 与 VAE）

- **课程**：中山大学《机器学习与数据挖掘》
- **总分**：12.0 分（其中代码与结果评测 7.0 分，实验报告分析 5.0 分）
- **建议周期**：第 1–2 周（约 12–14 天；完成必做部分约 8–10 小时，含选做拓展约 12–15 小时）
- **对应课件**：`Lec16-隐变量模型`、`Lec17-EM算法`、`Lec18-变分自编码器`（选做拓展衔接 `Lec19-扩散模型`）

---

## 一、实验目标

本项目围绕概率隐变量模型与深度生成模型展开，包含两个必做实验与一项选做拓展实验：

1. **GMM 与 EM 算法（Lec 16–17）**：基于纯 NumPy 实现高斯混合模型的 EM 算法，验证对数似然在迭代过程中的单调性，并分析病态/近奇异协方差及数值下溢问题的处理方法。
2. **变分自编码器 VAE（Lec 18）**：基于 PyTorch 实现重参数化采样与 ELBO 损失，定量对比 $\beta \in \{0.0, 1.0, 5.0\}$（分别对应普通 AE、标准 VAE、强 KL 正则 $\beta$-VAE）在重构误差、先验采样质量与隐空间线性可分性上的差异。
3. **拓展实验（选做，二选一）**：
   - 在二维瑞士卷数据上实现简化版 **DDPM（Lec 19）**，并与 2D VAE 对比分布拟合质量与采样耗时；
   - 或在 Fashion-MNIST 上实现 **条件 VAE（cVAE）**，完成按类别控制的图像生成。

---

## 二、环境与目录说明

```text
student_release/
├── README_项目三实验指导书.md
├── requirements.txt
├── report.md                      # 报告模板（Markdown 格式，建议 2000 字以内）
├── data/
│   ├── dataset1_standard.npz      # 标准球形簇（含 X_train, X_test, n_components）
│   ├── dataset2_anisotropic.npz   # 非球形高偏心率簇（用于对比 GMM 与 K-Means）
│   └── dataset3_singular.npz      # 近奇异协方差与离群点测试集（用于检验数值稳定性）
└── src/
    ├── gmm_em.py                  # 任务 1：实现标记 TODO 的 3 个核心方法
    ├── vae.py                     # 任务 2：实现 reparameterize 与 vae_loss
    ├── challenge_ddpm_2d.py       # 任务 3 选项 ①：2D 瑞士卷简化版 DDPM
    ├── challenge_cvae.py          # 任务 3 选项 ②：Fashion-MNIST 条件 VAE
    └── run_all.py                 # 统一运行入口，自动导出 outputs/ 与 figures/
```

安装依赖：
```bash
pip install -r requirements.txt
```

> **运行环境提示**：
> - GMM-EM 与 2D DDPM 仅使用 CPU 即可在 2 分钟内完成；Fashion-MNIST 的 3 组 $\beta$-VAE 在普通笔记本 GPU 或 Colab T4 上总计约 3–6 分钟，纯 CPU 运行时也可通过 `--epochs` 调整迭代轮数先做调试。
> - 若校园网下载 Fashion-MNIST 较慢或超时，可手动下载 `FashionMNIST/raw/` 下的 4 个原始压缩文件并放入 `data/fashion_mnist/FashionMNIST/raw/`，代码会自动跳过下载。

---

## 三、实验任务与实现要求

### 任务 1：手写 GMM-EM（对应评测 3.0 分，报告分析 1.0 分）
打开 `src/gmm_em.py`，在 `GMMFromScratch` 类中实现以下三个方法（要求纯 NumPy 实现，**禁止使用** `sklearn` 中的 `GaussianMixture` 或 `scipy.stats.multivariate_normal`）：

1. `compute_log_likelihood(self, X)`：返回形状为 `(N, K)` 的矩阵，第 `(n, k)` 元素为
   $$\log\big(\pi_k \mathcal{N}(x_n \mid \mu_k, \Sigma_k)\big)$$
   建议使用 `np.linalg.slogdet` 与 `np.linalg.solve`（或 Cholesky 分解）计算对数行列式与马氏距离，避免直接求逆和浮点下溢；当协方差接近奇异时注意配合正则化处理。
2. `e_step(self, X)`：返回 `(resp, total_log_likelihood)`，其中 `resp` 形状为 `(N, K)`，每行非负且和为 1。计算归一化项时请使用 Log-Sum-Exp 技巧以保证数值稳定。
3. `m_step(self, X, resp)`：根据责任度 `resp` 原地更新 `self.weights_`、`self.means_` 和 `self.covariances_`，在更新协方差矩阵时加入 `self.reg_covar * np.eye(D)` 并建议做对称化 `0.5 * (cov + cov.T)`。

运行后会自动在 3 份数据集上完成 GMM 与纯 NumPy K-Means 的对比，生成 `figures/fig1_gmm_vs_kmeans.png`（测试集聚类对比）与 `figures/fig2_em_loglik.png`（训练集对数似然收敛曲线）。其中，`dataset3_singular` 包含近共线小簇与少量离群点，主要考察数值稳定性（无奇异报错、无 `NaN` 且测试集对数似然合理）；由于离群点会占用高斯分量，`fig1` 中该数据集的聚类划分与 K-Means 存在差异属正常现象，非球形簇的聚类对比请重点观察 `dataset2_anisotropic`。

### 任务 2：手写 VAE 与 $\beta$ 消融实验（对应评测 2.0 分，报告分析 2.5 分）
打开 `src/vae.py`，完成以下两个函数：

1. `reparameterize(mu, logvar)`：实现重参数化采样 $z = \mu + \sigma \odot \epsilon$（其中 $\sigma = \exp(0.5 \cdot \log \sigma^2)$，$\epsilon \sim \mathcal{N}(0, I)$），确保反向传播时梯度能够正常流向 `mu` 与 `logvar`。
2. `vae_loss(recon_x, x, mu, logvar, beta=1.0)`：计算平均每样本的负 ELBO 损失：
   - 重构项：像素维度求和、batch 维度取平均的二元交叉熵（BCE）；
   - 解析高斯 KL 散度：
     $$D_{\text{KL}}\big(\mathcal{N}(\mu, \operatorname{diag}(\sigma^2)) \,\|\, \mathcal{N}(0, I)\big) = -\frac{1}{2} \sum_{j=1}^{d} \big(1 + \log\sigma_j^2 - \mu_j^2 - \sigma_j^2\big)$$
   - 总损失：`total_loss = recon_loss + beta * kl_loss`，返回 `(total_loss, recon_loss, kl_loss)`。

`run_all.py` 会依次训练 $\beta \in \{0.0, 1.0, 5.0\}$ 三组模型，在 Fashion-MNIST 测试集上统计 `test_recon_loss`、`test_kl`、`prior_sample_score`（先验采样经内置轻量辅助分类器计算的轻量 Inception Score，综合衡量生成图像的可辨识度与类别多样性，范围 1–10，越高越好）与 `linear_probe_acc`（冻结编码器后隐变量均值接线性分类器的测试准确率），并保存 `figures/fig3_vae_beta_comparison.png`。

### 任务 3：拓展实验（选做，二选一；对应评测 1.0 分，报告分析 1.5 分）
- **选项 ①（衔接 Lec 19）：2D 瑞士卷简化版 DDPM**（`src/challenge_ddpm_2d.py`）
  - 完成 `q_sample`（前向闭式加噪）、`train_ddpm_2d` 中的噪声预测 MSE 损失，以及 `p_sample_loop`（逆向逐步去噪采样）。
  - 运行后自动在同一 2D 数据上对比 DDPM 与 2D VAE 的有偏 RBF 核 $\text{MMD}^2$ 分布距离及 1000 样本采样耗时（ms），导出 `figures/fig4_challenge.png`。
- **选项 ②：Fashion-MNIST 条件 VAE（cVAE）**（`src/challenge_cvae.py`）
  - 完成 `CVAE` 类中的 `encode`、`decode` 与 `forward`（将类别 one-hot 向量拼接至编码器与解码器输入）。
  - 运行后导出 10 类 × 8 列可控生成网格 `figures/fig4_challenge.png`，并由内置辅助分类器给出条件生成准确率 `cond_gen_acc`。

---

## 四、运行命令

```bash
# 仅运行必做实验（GMM-EM 与 beta-VAE）
python src/run_all.py --challenge none

# 运行必做实验 + 拓展选项 ①（2D DDPM）
python src/run_all.py --challenge ddpm

# 运行必做实验 + 拓展选项 ②（Fashion-MNIST cVAE）
python src/run_all.py --challenge cvae

# 分阶段调试示例（仅调试 GMM 或 2D DDPM）
python src/run_all.py --skip-vae --challenge ddpm
```

> 调试代码时可加上 `--epochs 2 --fast` 加快验证速度（辅助分类器缓存会自动按 `fast`/`full` 区分）。**正式提交前务必不加 `--fast` 完整运行一次。**

---

## 五、评分标准与等级划分

### 代码与结果评测（7.0 分）
| 归属 | 评测项 | 分值 | 判定说明 |
| :--- | :--- | :---: | :--- |
| 任务 1 | GMM `compute_log_likelihood` / `e_step` 形状与归一化 | 0.5 | 禁用 `sklearn` 与 `scipy.stats.multivariate_normal` |
| 任务 1 | GMM 对数似然单调不减 | 0.5 | 迭代序列满足 `ll[t+1] >= ll[t] - 1e-6` |
| 任务 1 | `dataset3_singular.npz` 数值稳定性 | 1.0 | 无奇异报错、无 `NaN`，且测试集平均对数似然 `> -20.0` |
| 任务 1 | `dataset2_anisotropic.npz` 测试集 ARI | 1.0 | `ARI >= 0.85` 得 1.0，`>= 0.70` 得 0.5，否则 0 |
| 任务 2 | VAE `reparameterize` 随机性、数值与梯度检查 | 0.5 | 采样具随机性且对 `mu`、`logvar` 均存在有限非零梯度 |
| 任务 2 | VAE `vae_loss` 解析 KL 精度（含 $\beta=0, 1, 5$） | 0.5 | 与参考值误差 `< 1e-4` |
| 任务 2 | `metrics.json` 三组 $\beta$ 完整指标与表征达标 | 1.0 | 三组字段齐全且 $\beta=1.0$ 时 `linear_probe_acc >= 0.70` 得 1.0（不足 0.70 但字段齐全得 0.5） |
| 图表 | 必做可视化图像 `fig1`、`fig2`、`fig3`（任务 1–2） | 1.0 | 按要求生成并提交 `fig1`、`fig2`、`fig3` 三张清晰的实验结果图（按实际提交张数折算） |
| 任务 3 | 选做拓展（`ddpm` 或 `cvae` 功能测试 + 指标 + `fig4`） | 1.0 | 二选一通过全部测试即得 1.0 |

### 实验报告分析（5.0 分）
- **GMM 原理与数值稳定分析（1.0 分）**：非球形簇下 GMM 相比 K-Means 的优势分析（0.5）；近奇异协方差/下溢成因及代码中的稳定化措施（0.5）。
- **$\beta$-VAE 消融诊断（2.5 分）**：定量表齐全且与 `metrics.json` 一致（0.5）；`fig3` 图像清晰完整且与文字描述一致（0.5）；解释 $\beta=0.0$ 先验采样较差的原因（0.5）；结合 ELBO 解释 $\beta=5.0$ 后验坍缩与重构模糊现象（0.5）；结合 `linear_probe_acc` 总结重构清晰度、生成质量与表征能力之间的取舍关系（0.5）。
- **选做拓展实验分析（1.5 分）**：`fig4` 图像清晰完整（0.5）；实现细节与数学表述准确且与代码一致（0.5）；定量对比与优缺点分析（0.5）。

### 等级参考区间（总分 12.0 分）
- **A**：`[10.8, 12.0]`（必做部分完整正确、分析深入，并较好地完成选做拓展实验）
- **B**：`[9.0, 10.8)`（必做部分全部通过，完成 $\beta$-VAE 对比与分析）
- **C**：`[7.2, 9.0)`（基础功能可运行，但在数值稳定性或理论分析方面存在不足）
- **D**：`[0, 7.2)`（违规调用禁用库、核心功能测试未通过、无法复现或数据失实）

> **学术诚信要求**：实验报告中的数据、图表与结论须由本人代码实际运行生成，并与 `outputs/metrics.json`、`figures/` 及源代码保持一致。如发现数据不一致或伪造结果，对应部分将不予计分。

---

## 六、提交规范

请将以下文件整理并打包为 **`学号_姓名.zip`**。注意**不要**包含 `data/`（含 Fashion-MNIST 原始缓存和 `.pt` 辅助模型缓存）以及 `src/__pycache__/`：

```text
学号_姓名/
├── src/
│   ├── gmm_em.py
│   ├── vae.py
│   ├── challenge_ddpm_2d.py
│   ├── challenge_cvae.py
│   └── run_all.py
├── outputs/
│   └── metrics.json
├── figures/
│   ├── fig1_gmm_vs_kmeans.png
│   ├── fig2_em_loglik.png
│   ├── fig3_vae_beta_comparison.png
│   └── fig4_challenge.png          # 仅完成选做拓展实验时提交
└── report.md
```
