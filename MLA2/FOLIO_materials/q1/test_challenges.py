"""Q1 挑战题本地自测；不使用隐藏评测，也不写入结果文件。"""

import json

import z3

from fol_invalid import ParseError, parse as parse_checked
from fol_nonstandard import parse as parse_nonstandard
from fol_z3 import parse as parse_z3, prove
from test_public import CASES


VALID_CASES = [
    ("¬P(a) ∨ Q(a) ∧ R(a,b)", "Or(Not(P(a)), And(Q(a), R(a, b)))"),
    ("P(a) → Q(a) → R(a,b)", "Implies(P(a), Implies(Q(a), R(a, b)))"),
    ("∀x. ∃y. R(x,y)", "ForAll([x], Exists([y], R(x, y)))"),
    ("∀x. (P(x) → Q(x))", "ForAll([x], Implies(P(x), Q(x)))"),
    ("∀x P(x)", "ForAll([x], P(x))"),
    ("∀x(P(x) → Q(x))", "ForAll([x], Implies(P(x), Q(x)))"),
    ("∀x∃y R(x,y)", "ForAll([x], Exists([y], R(x, y)))"),
    ("¬f(a) = b", "Not((f(a) == b))"),
    ("∀x. P(x) → Q(a)", "Implies(ForAll([x], P(x)), Q(a))"),
    ("P(a) ↔ Q(a) ↔ R(a,b)", "((P(a) == Q(a)) == R(a, b))"),
    ("(((P(a)))) ∨ Q(a) ∨ R(a,b)", "Or(Or(P(a), Q(a)), R(a, b))"),
    ("P(a) ∧ Q(a) ∧ R(a,b)", "And(And(P(a), Q(a)), R(a, b))"),
]

INVALID_CASES = [
    ("P()", "MISSING_TERM", 2),
    ("P(a) ∨ f", "MISSING_FORMULA", 7),
    ("P(a) ∧", "MISSING_FORMULA", 6),
    ("R(a,,b)", "MISSING_TERM", 4),
    ("∀. P(a)", "MISSING_VARIABLE", 1),
    ("∀x", "MISSING_FORMULA", 2),
    ("(P(a) ∨ Q(a)", "MISSING_RPAREN", 12),
    ("  a =  ", "MISSING_TERM", 7),
    ("P(a))", "UNEXPECTED_TOKEN", 4),
    ("P(a) Q(a)", "UNEXPECTED_TOKEN", 5),
    ("a = b = c", "UNEXPECTED_TOKEN", 6),
    ("P（a）", "INVALID_CHARACTER", 1),
    ("  ∃  . P(a)", "MISSING_VARIABLE", 5),
    ("  ", "MISSING_FORMULA", 2),
]

SOLVER_CASES = [
    (["(∀x. P(x))", "(∀x. (P(x) → Q(x)))"], "(∀x. Q(x))", "unsat"),
    (["P(a)"], "Q(a)", "sat"),
    (["(f(a) = b)", "P(f(a))"], "P(b)", "unsat"),
    (["(∀x. (P(x) ∨ (∃x. Q(x))))"], "(∀x. (P(x) ∨ (∃y. Q(y))))", "unsat"),
    (["(∀x. (P(x) ∧ (∃x. Q(x))))"], "(∀x. Q(x))", "sat"),
    (["(R(a,b) ↔ R(b,a))", "R(a,b)"], "R(b,a)", "unsat"),
    (["(∀x. (P(x) ↔ Q(x)))", "(¬Q(a))"], "(¬P(a))", "unsat"),
]


def check_invalid(formula):
    try:
        return parse_checked(formula)
    except ParseError as error:
        return {"code": error.code, "position": error.position}


def check_solver(premises, conclusion):
    result = prove(premises, conclusion)
    return {
        "status": result.status,
        "has_countermodel": isinstance(result.model, z3.ModelRef),
        "reason": result.reason,
    }


def check_public(formula):
    return {
        "7.1": parse_nonstandard(formula),
        "7.2": parse_checked(formula),
        "7.3_is_bool": isinstance(parse_z3(formula), z3.BoolRef),
    }


def run_cases(section, cases):
    passed = 0
    for index, (inputs, expected, run) in enumerate(cases, 1):
        try:
            actual = run(*inputs)
        except Exception as error:
            actual = f"{type(error).__name__}: {error}"
        success = actual == expected
        passed += success
        print(f"{section}-{index:02d}: {'PASS' if success else 'FAIL'}")
        for label, value in (("输入", inputs), ("预期", expected), ("实际", actual)):
            print(f"  {label}：{json.dumps(value, ensure_ascii=False)}")
    print(f"{section} 小结：{passed}/{len(cases)} 通过\n")
    return passed == len(cases)


def main():
    print("Q1 挑战题自测（本地用例，不是教师隐藏评测）")
    print("复跑：python q1/test_challenges.py")
    print("7.1 → fol_nonstandard.py 的 parse")
    print("7.2 → fol_invalid.py 的 parse")
    print("7.3 → fol_z3.py 的 prove")
    print("兼容 → 三个挑战解析入口对 10 个基础题公开输入的检查\n")
    results = [
        run_cases("7.1", [((formula,), expected, parse_nonstandard)
                          for formula, expected in VALID_CASES]),
        run_cases("7.2", [((formula,), {"code": code, "position": position}, check_invalid)
                          for formula, code, position in INVALID_CASES]),
        run_cases("7.3", [((premises, conclusion),
                          {"status": status, "has_countermodel": status == "sat", "reason": None},
                          check_solver)
                          for premises, conclusion, status in SOLVER_CASES]),
        run_cases("兼容", [((formula,), {"7.1": expected, "7.2": expected, "7.3_is_bool": True},
                          check_public)
                          for formula, expected in CASES]),
    ]
    print("全部自测通过。" if all(results) else "有用例未通过。")
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
