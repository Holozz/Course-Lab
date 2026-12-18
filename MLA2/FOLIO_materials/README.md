# 编程作业：一阶逻辑与 Z3

这是一个大题，包含三个小问。摘要题面见根目录 `assignment.tex`。
详细说明按路径区分：第一问看 `q1/README.md`，第二问看 `q2/README.md`；当前根目录 `README.md` 说明运行和提交。

| 小问 | 输入 | 主要工作 | 需要保存的结果 |
|---|---|---|---|
| （1） | 完整括号的一阶公式字符串 | 转换为Z3Py风格字符串 | 完整代码及10个公开示例结果 |
| （2） | FOLIO的50条自然语言前提与结论 | 大模型形式化、工具包转换、Z3蕴含判断和准确率统计 | 形式化过程文件及results.json |
| （3） | 第二问的错误/失败案例 | 解释原因、修正并复查 | report.pdf中的案例分析 |

本作业可独立完成，也可两人合作，最多两人一组。第一问的100个标准评测用例与挑战题评测集未包含在材料中；10个公开示例用于自查。

## 运行

Python 3.10或以上。从本目录执行：

```bash
python -m pip install -r requirements.txt
python q2/kit_example.py
```

完成代码和记录后：

```bash
python q1/test_public.py
python q2/pipeline.py
```

第二问读取保存在results.json中的公式，不重新调用大模型。
第一问解析逻辑和第二问公式须补全；编号1—10的过程路径须填写，编号11—50可留空。

允许补全框架，也允许自行编写代码。需要保留：

- `q1/fol_standard.py` 中的 `parse(formula)` 接口；
- `python q1/test_public.py` 与 `python q2/pipeline.py` 两个入口；
- 规定结果文件的路径与字段。
第一问四个模板位于q1/，须全部保留。挑战题仍为可选，未完成时保留空字符串或None返回值。新增模块随完整作业压缩包一并提交，在report.pdf说明思想与实现细节。
第一问基础题只做字符串转换；可选挑战题的异常接口和Z3推导接口见 `q1/README.md` 第7节；第二问使用unicode-logic-kit完成转换、Z3完成推理。

## 第二问只保留两类记录

- `q2/formalizations/`：编号1—10的实际形式化过程，TXT/PDF/HTML/JSON等格式均可，一条一个文件或合并文件均可，须按id标记。
- `q2/results.json`：50条原文、采用公式、Z3状态、预测与标准答案、是否正确，以及过程文件路径。

不要求formalizations.json或固定的对话JSON结构，也不要求model_info.json、results.csv、summary.json。
模型、提示词、准确率只需在report.pdf中统一说明。详细字段和网页版/API保存方法见 `q2/README.md`。

## 提交清单

压缩包命名：学号_姓名.zip，并在报告中列出成员及分工。

| 文件或目录 | 内容 |
|---|---|
| q1/fol_standard.py、fol_nonstandard.py、fol_invalid.py、fol_z3.py及新增模块 | 四个模板均保留；基础题及前两个挑战题提供 `parse(formula)`，Z3挑战题提供 `prove(...)`；未完成挑战题保留默认返回值 |
| q1/test_public.py | 给出的10个公开示例测试，内容保持不变 |
| q1/test_results.json、test_results.txt | 自动生成的逐个测试结果 |
| q2/pipeline.py及新增模块 | 工具转换、Z3蕴含判断、准确率统计代码；API方式另附调用脚本 |
| q2/formalizations/ | 编号1—10的完整可见形式化过程，标明样本id和采用版本 |
| q2/results.json | 50条完整推理结果；每个字段的含义见q2/README.md |
| report.pdf | 第一问思想与结果；第二问模型、实际提示词和准确率；第三问约3个错误案例 |

保留提供的原始数据与标准标签，便于复现；不要提交虚拟环境、依赖安装目录或密钥。
报告以PDF提交，按三个小问组织，具体要求见 assignment.tex。

## 数据

50条沿用官方FOLIO v0.0验证集前50条，编号1—50，顺序不变。
来源：https://github.com/Yale-LILY/FOLIO/blob/main/data/v0.0/folio-validation.jsonl
标准标签只在评测时使用，不提供给大模型；疑似标注问题写入错误分析，不改原始标签。
