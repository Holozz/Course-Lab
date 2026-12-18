"""标准题。请保留文件名及 parse 接口，可以自行增加辅助函数。"""

def parse(formula: str) -> str:
    """将合法的标准输入转换为指定格式的字符串。"""
    # TODO：实现标准公式转换。
    return parse_formula("".join(formula.split()))

BINARY = {
    "∧": "And",
    "∨": "Or",
    "→": "Implies",
    "↔": "==",
}
QUANTIFIERS = {"∀": "ForAll", "∃": "Exists"}
NEGATION = "¬"
EQUALITY = "="


def top_level(text: str):
    depth = 0
    for index, symbol in enumerate(text):
        if depth == 0:
            yield index, symbol
        if symbol == "(":
            depth += 1
        elif symbol == ")":
            depth -= 1


def parse_term(text: str) -> str:
    name, opening, rest = text.partition("(")
    if not opening:
        return name

    arguments = rest[:-1]
    commas = [index for index, symbol in top_level(arguments) if symbol == ","]
    boundaries = [-1, *commas, len(arguments)]
    parts = [
        parse_term(arguments[start + 1:end])
        for start, end in zip(boundaries, boundaries[1:])
    ] if arguments else []
    return f"{name}({', '.join(parts)})"


def parse_formula(text: str) -> str:
    while text.startswith("(") and len(list(top_level(text))) == 1:
        text = text[1:-1]

    first = text[0]
    if first == NEGATION:
        return f"Not({parse_formula(text[1:])})"

    if first in QUANTIFIERS:
        variable, _, body = text[1:].partition(".")
        return f"{QUANTIFIERS[first]}([{variable}], {parse_formula(body)})"

    for index, symbol in top_level(text):
        if symbol in BINARY:
            left = parse_formula(text[:index])
            right = parse_formula(text[index + 1:])
            if symbol == "↔":
                return f"({left} == {right})"
            return f"{BINARY[symbol]}({left}, {right})"

        if symbol == EQUALITY:
            left = parse_term(text[:index])
            right = parse_term(text[index + 1:])
            return f"({left} == {right})"

    return parse_term(text)