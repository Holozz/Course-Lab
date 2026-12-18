"""10个公开示例：去除空白后比较字符串，不调用 Z3。"""
import json
from pathlib import Path
from fol_standard import parse

CASES = [('P(a)', 'P(a)'), ('((P(a) ∧ (¬Q(b))) ∨ R(a,b))', 'Or(And(P(a), Not(Q(b))), R(a, b))'), ('(∀x. (P(x) → Q(x)))', 'ForAll([x], Implies(P(x), Q(x)))'), ('(∃x. (P(x) ∧ R(x,a)))', 'Exists([x], And(P(x), R(x, a)))'), ('(∀x. (∃y. R(x,y)))', 'ForAll([x], Exists([y], R(x, y)))'), ('(∃y. (∀x. R(x,y)))', 'Exists([y], ForAll([x], R(x, y)))'), ('(∀x. (∀y. (∀z. ((R(x,y) ∧ R(y,z)) → R(x,z)))))', 'ForAll([x], ForAll([y], ForAll([z], Implies(And(R(x, y), R(y, z)), R(x, z)))))'), ('(∃x. (P(x) ∧ (∀y. (P(y) → (y = x)))))', 'Exists([x], And(P(x), ForAll([y], Implies(P(y), (y == x)))))'), ('(∀x. ((f(g(x,a)) = b) → R(x,f(x))))', 'ForAll([x], Implies((f(g(x, a)) == b), R(x, f(x))))'), ('(∀x. (P(x) ↔ (∃y. (Q(y) ∧ S(x,y,g(x,y))))))', 'ForAll([x], (P(x) == Exists([y], And(Q(y), S(x, y, g(x, y))))))')]


def main():
    rows = []
    lines = []
    for i, (source, expected) in enumerate(CASES, 1):
        row = {"id": i, "formula": source, "expected": expected,
               "actual": None, "result": "FAIL", "error": ""}
        try:
            actual = parse(source)
            row["actual"] = actual
            if not isinstance(actual, str):
                raise TypeError("parse 必须返回字符串")
            if "".join(actual.split()) == "".join(expected.split()):
                row["result"] = "PASS"
        except Exception as error:
            row["error"] = f"{type(error).__name__}: {error}"
        rows.append(row)
        lines.append(f"测试 {i}: {row['result']}" +
                     (f" ({row['error']})" if row["error"] else ""))
    passed = sum(row["result"] == "PASS" for row in rows)
    lines.append(f"通过 {passed}/{len(CASES)}")
    folder = Path(__file__).resolve().parent
    (folder / "test_results.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "test_results.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if passed == len(CASES) else 1


if __name__ == "__main__":
    raise SystemExit(main())
