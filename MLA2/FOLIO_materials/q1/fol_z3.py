"""挑战题 7.3。请保留文件名及 prove 接口，可以自行增加辅助函数。

实现本题时安装 z3-solver。
"""

from __future__ import annotations

from dataclasses import dataclass

import z3

if __package__:
    from .fol_nonstandard import _parse_tree
else:
    from fol_nonstandard import _parse_tree


@dataclass
class ProofResult:
    status: str  # "unsat"、"sat" 或 "unknown"
    model: z3.ModelRef | None = None
    reason: str | None = None


class _Symbols:
    def __init__(self):
        self.domain = z3.DeclareSort("D")
        self.constants = {}
        self.functions = {}
        self.predicates = {}

    def application(self, table, name, args, result_sort):
        key = name, len(args)
        if key not in table:
            table[key] = z3.Function(name, *([self.domain] * len(args)), result_sort)
        return table[key](*args)

    def term(self, node, bindings):
        name, children = node
        if children:
            args = [self.term(child, bindings) for child in children]
            return self.application(self.functions, name, args, self.domain)
        if name in bindings:
            return bindings[name]
        if name not in self.constants:
            self.constants[name] = z3.Const(name, self.domain)
        return self.constants[name]

    def formula(self, node, bindings):
        kind, *parts = node
        if kind == "predicate":
            name, children = parts
            args = [self.term(child, bindings) for child in children]
            return self.application(self.predicates, name, args, z3.BoolSort())
        if kind == "=":
            return self.term(parts[0], bindings) == self.term(parts[1], bindings)
        if kind in ("∀", "∃"):
            name, body = parts
            variable = z3.FreshConst(self.domain, prefix=name)
            scoped = {**bindings, name: variable}
            quantifier = z3.ForAll if kind == "∀" else z3.Exists
            return quantifier([variable], self.formula(body, scoped))
        if kind == "¬":
            return z3.Not(self.formula(parts[0], bindings))
        left, right = (self.formula(child, bindings) for child in parts)
        if kind == "↔":
            return left == right
        return {"∧": z3.And, "∨": z3.Or, "→": z3.Implies}[kind](left, right)


def parse(formula: str, symbols: _Symbols | None = None) -> z3.BoolRef:
    """把公式直接转换成 Z3 布尔表达式，可共享符号表。"""
    if symbols is None:
        symbols = _Symbols()
    return symbols.formula(_parse_tree(formula), {})


def prove(
    premises: list[str],
    conclusion: str,
    timeout_ms: int = 5000,
) -> ProofResult | None:
    """判断前提是否推出结论，返回 ProofResult。"""
    symbols = _Symbols()
    solver = z3.Solver()
    solver.set(timeout=timeout_ms)
    solver.add(*(parse(premise, symbols) for premise in premises))
    solver.add(z3.Not(parse(conclusion, symbols)))
    status = solver.check()
    if status == z3.sat:
        return ProofResult("sat", model=solver.model())
    if status == z3.unknown:
        return ProofResult("unknown", reason=solver.reason_unknown())
    return ProofResult("unsat")
