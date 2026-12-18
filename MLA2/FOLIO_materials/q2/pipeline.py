"""第二问批量框架：读入保存的公式，调用工具包和 Z3，再比较标准答案。

输入：q2/results.json。原始自然语言已预填；把从大模型回答中采用的
      前提公式、结论公式填进去即可。
输出：更新同一个 q2/results.json，填入 Z3 状态、预测、标准标签和是否正确。
      正确条数与准确率打印到终端，不额外生成 CSV 或汇总 JSON。
      模型名称、日期、实际提示词和最终准确率写入 report.pdf。

这里不调用大模型。网页对话或 API 调用的过程单独保存在 q2/formalizations/。
补全三个 TODO；也可自行实现，但保留 python q2/pipeline.py 这个入口。
"""
import json
from pathlib import Path
import z3
from unicode_logic_kit import MSFLParser, Z3Env

# 所有路径以本文件所在目录 q2/ 为基准，不依赖当前终端的位置。
HERE = Path(__file__).resolve().parent
SOLVER_TIMEOUT_MS = 5000  # 每次 check 的限时；若调整，在报告中说明。
LABELS = {"True", "False", "Uncertain"}


def convert_with_kit(premises_fol, conclusion_fol):
    """TODO 1：Unicode公式字符串 -> (Z3前提列表, Z3结论)。
    新建 MSFLParser 和 Z3Env，同一样本的所有公式共用 env。
    逐个调用 parser.parse(text).to_z3(env)。参考 kit_example.py。
    """
    parser = MSFLParser()
    env = Z3Env()
    premises = [parser.parse(text).to_z3(env) for text in premises_fol]
    conclusion = parser.parse(conclusion_fol).to_z3(env)

    return premises, conclusion
    raise NotImplementedError("TODO 1: 公式解析与转换")


def check_entailment(premises, query, timeout_ms):
    """TODO 2：用Z3检查前提是否蕴含结论，返回 (prediction, details)。
    先检查KB，再分别检查KB∧¬Q、KB∧Q；不可同时添加Q和¬Q。
    details 固定为：
        {"kb_status": None, "kb_not_query_status": None,
         "kb_query_status": None, "reasons": {}}
    未运行的检查为None；unknown的原因写入reasons。
    prediction 是True/False/Uncertain/Inconsistent/Unknown之一的字符串。
    """
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    solver.add(*premises)

    base = solver.check()
    details = {"kb_status": None, "kb_not_query_status": None,
               "kb_query_status": None, "reasons": {}}
    details["kb_status"] = str(base)
    if base == z3.unsat:
        return "Inconsistent", details
    if base == z3.unknown:
        details["reasons"]["kb_status"] = solver.reason_unknown()
        return "Unknown", details

    results = []
    for name, extra in [("kb_not_query_status", z3.Not(query)), ("kb_query_status", query)]:
        # push 保存当前前提，pop 撤销本次额外加入的查询。
        # 两个查询必须分别检查，不能把 Q 和 ¬Q 同时加入后检查。
        solver.push()
        solver.add(extra)
        status = solver.check()
        details[name] = str(status)
        if status == z3.unknown:
            details["reasons"][name] = solver.reason_unknown()
        results.append(status)
        solver.pop()

    # KB∧¬Q 不可满足说明 KB 蕴含 Q；另一个方向同理。
    if results == [z3.unsat, z3.sat]:
        label = "True"
    elif results == [z3.sat, z3.unsat]:
        label = "False"
    elif results == [z3.sat, z3.sat]:
        label = "Uncertain"
    else:
        label = "Unknown"  # 不能将 unknown 当作 Uncertain
    return label, details
    raise NotImplementedError("TODO 2: Z3蕴含判断")


def evaluate(records):
    """TODO 3：比较prediction和gold_label，并写入每条的is_correct。
    返回 {"total": 50, "correct_count": 正确条数,
          "failure_count": 失败条数, "accuracy": 百分数数值}。
    失败是预测不属于三个标签的记录，仍计入50条总数。
    accuracy例如72.0而不是0.72；这个汇总只打印，不另存文件。
    """
    correct_count = 0
    failure_count = 0
    for record in records:
        if record["prediction"] == record["gold_label"]:
            correct_count += 1
            record["is_correct"] = True
        else: record["is_correct"] = False
        if record["prediction"] not in LABELS:
            failure_count += 1
    return {"total": 50, "correct_count": correct_count,
          "failure_count": failure_count, "accuracy": correct_count*2.0}
    raise NotImplementedError("TODO 3: 比较标签与统计准确率")


def read_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def by_id(rows, name):
    """验证编号，避免重复、漏掉失败样本或顺序错位。"""
    if not isinstance(rows, list) or len(rows) != 50:
        raise ValueError(f"{name} 必须是含50条记录的JSON数组")
    ids = [row.get("id") for row in rows]
    if any(type(i) is not int for i in ids) or set(ids) != set(range(1, 51)):
        raise ValueError(f"{name} 的id必须为1—50，每个一次")
    return {row["id"]: row for row in rows}


def main():
    # 1. 读取原文和工作记录。结果文件中只需事先填写采用的公式及过程路径。
    raw = by_id(read_json("FOLIO_50_NL.json"), "原始数据")
    work = by_id(read_json("results.json"), "工作记录")
    records = []
    for i in range(1, 51):
        item = work[i]
        # 每次运行重置求解字段，但保留已填的公式、原文和过程引用。
        # 原文统一从原始数据读取，避免手工抄写发生变化。
        record = {**raw[i], "premises_fol": item.get("premises_fol", []),
                  "conclusion_fol": item.get("conclusion_fol", ""),
                  "z3": {"kb_status": None, "kb_not_query_status": None,
                         "kb_query_status": None, "reasons": {}},
                  "prediction": "Error", "gold_label": None, "is_correct": False,
                  "process_record": item.get("process_record", ""), "error": ""}
        try:
            ps, q = record["premises_fol"], record["conclusion_fol"]
            if not isinstance(ps, list) or not ps or not all(isinstance(p,str) and p.strip() for p in ps):
                raise ValueError("没有可采用的前提公式；保留样本并记失败")
            if not isinstance(q,str) or not q.strip():
                raise ValueError("没有可采用的结论公式")
            # 2. 此时只用公式，不用标准标签；每条单独转换与推理。
            premises, query = convert_with_kit(ps, q)
            label, details = check_entailment(premises, query, SOLVER_TIMEOUT_MS)
            if label not in LABELS | {"Inconsistent", "Unknown"}:
                raise ValueError("预测标签不符合约定")
            record["prediction"], record["z3"] = label, details
        except NotImplementedError:
            raise
        except Exception as error:
            record["error"] = f"{type(error).__name__}: {error}"
        records.append(record)

    # 3. 求解结束后才读取标准标签；它们不参与模型形式化或Z3推理。
    gold = by_id(read_json("reference_labels.json"), "标准标签")
    for record in records:
        record["gold_label"] = gold[record["id"]]["label"]
    summary = evaluate(records)
    (HERE / "results.json").write_text(json.dumps(records,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    print("已更新 q2/results.json；将实际模型、提示词和准确率写入 report.pdf。")


if __name__ == "__main__":
    main()
