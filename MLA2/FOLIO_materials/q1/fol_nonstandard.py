"""挑战题 7.1。请保留文件名及 parse 接口，可以自行增加辅助函数。"""

import re


TOKEN = re.compile(r"(?P<NAME>[A-Za-z_][A-Za-z_0-9]*)|(?P<SPACE>\s+)|(?P<SYMBOL>[(),.=¬∀∃∧∨→↔])")
PRECEDENCE = {"↔": 1, "→": 2, "∨": 3, "∧": 4}
CONSTRUCTORS = {"¬": "Not", "∀": "ForAll", "∃": "Exists",
                "∧": "And", "∨": "Or", "→": "Implies"}
ERROR_MESSAGES = {
    "MISSING_TERM": "缺少项",
    "MISSING_FORMULA": "缺少公式",
    "MISSING_VARIABLE": "量词后缺少变量名",
    "MISSING_RPAREN": "缺少右括号",
    "UNEXPECTED_TOKEN": "公式后有多余记号",
    "INVALID_CHARACTER": "出现非法字符",
}


class _SyntaxError(ValueError):
    def __init__(self, position, code):
        self.position = position
        self.code = code
        self.message = ERROR_MESSAGES[code]
        super().__init__(f"位置 {position}：{self.message}")


def _tokenize(source):
    position = 0
    while position < len(source):
        match = TOKEN.match(source, position)
        if match is None:
            raise _SyntaxError(position, "INVALID_CHARACTER")
        if match.lastgroup != "SPACE":
            kind = "NAME" if match.lastgroup == "NAME" else match[0]
            yield kind, match[0], position
        position = match.end()
    yield "EOF", "", len(source)


class _Parser:
    def __init__(self, source):
        self.tokens = iter(_tokenize(source))
        self.current = next(self.tokens)

    @property
    def kind(self):
        return self.current[0]

    def _advance(self):
        token = self.current
        self.current = next(self.tokens)
        return token

    def _accept(self, kind):
        if self.kind == kind:
            return self._advance()
        return None

    def _expect(self, kind, code):
        token = self._accept(kind)
        if token is None:
            raise _SyntaxError(self.current[2], code)
        return token

    def _term(self):
        _, name, _ = self._expect("NAME", "MISSING_TERM")
        args = ()
        if self._accept("("):
            parameters = [self._term()]
            while self._accept(","):
                parameters.append(self._term())
            self._expect(")", "MISSING_RPAREN")
            args = tuple(parameters)
        return name, args

    def _prefix(self):
        if self._accept("¬"):
            return "¬", self._prefix()
        if self.kind in ("∀", "∃"):
            quantifier, _, _ = self._advance()
            _, variable, _ = self._expect("NAME", "MISSING_VARIABLE")
            self._accept(".")
            return quantifier, variable, self._prefix()
        if self._accept("("):
            body = self._formula()
            self._expect(")", "MISSING_RPAREN")
            return body
        position = self.current[2]
        if self.kind != "NAME":
            raise _SyntaxError(position, "MISSING_FORMULA")
        name, args = self._term()
        if self._accept("="):
            return "=", (name, args), self._term()
        if not args:
            raise _SyntaxError(position, "MISSING_FORMULA")
        return "predicate", name, args

    def _formula(self, minimum=1):
        left = self._prefix()
        while PRECEDENCE.get(self.kind, 0) >= minimum:
            operator, _, _ = self._advance()
            precedence = PRECEDENCE[operator]
            right = self._formula(precedence if operator == "→" else precedence + 1)
            left = operator, left, right
        return left

    def parse(self):
        node = self._formula()
        if self.kind != "EOF":
            raise _SyntaxError(self.current[2], "UNEXPECTED_TOKEN")
        return node


def _parse_tree(formula):
    return _Parser(formula).parse()


def _format_application(name, arguments):
    return f"{name}({', '.join(_format_term(term) for term in arguments)})"


def _format_term(term):
    name, arguments = term
    return _format_application(name, arguments) if arguments else name


def _format_formula(node):
    kind, *parts = node
    if kind == "predicate":
        return _format_application(*parts)
    if kind == "=":
        return f"({_format_term(parts[0])} == {_format_term(parts[1])})"
    if kind == "↔":
        return f"({_format_formula(parts[0])} == {_format_formula(parts[1])})"
    if kind in ("∀", "∃"):
        variable, body = parts
        return f"{CONSTRUCTORS[kind]}([{variable}], {_format_formula(body)})"
    return f"{CONSTRUCTORS[kind]}({', '.join(map(_format_formula, parts))})"


def parse(formula: str) -> str:
    """支持文档规定的省略写法，返回标准输出字符串。"""
    return _format_formula(_parse_tree(formula))
