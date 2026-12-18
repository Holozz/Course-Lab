"""第二问工具使用示例：解析 Unicode 公式，转换为 Z3，再自己调用求解器。
运行 python kit_example.py；应输出 True / False / Uncertain 三个示例。
这是工具用法示例，不是 50 条数据的批量实验实现。
"""
from unicode_logic_kit import MSFLParser, Z3Env
import z3


def classify(premise_texts, query_text, timeout_ms=5000):
    # 每个样本新建环境；样本内所有前提和查询共用该环境。
    parser = MSFLParser()
    env = Z3Env()
    # parse 识别公式结构，to_z3 构造表达式；env 用于统一符号声明。
    premises = [parser.parse(text).to_z3(env) for text in premise_texts]
    query = parser.parse(query_text).to_z3(env)
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    solver.add(*premises)
    # 先确认前提一致。否则经典逻辑中能推出任意结论，不能做三类评测。
    base = solver.check()
    details = {"kb_status": str(base), "kb_not_query_status": None,
               "kb_query_status": None, "reasons": {}}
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


def main():
    # parse 识别公式结构，to_z3 构造表达式；env 用于统一符号声明。
    premises = ["∀x (Student(x) → Read(x))", "Student('alice')"]
    examples = [("Read('alice')", "True"),
                ("¬Read('alice')", "False"),
                ("Music('alice')", "Uncertain")]
    for query, expected in examples:
        actual, details = classify(premises, query)
        print(query, "=>", actual, details)
        assert actual == expected

if __name__ == "__main__":
    main()
