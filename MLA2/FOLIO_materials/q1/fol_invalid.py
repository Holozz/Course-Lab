"""挑战题 7.2。请保留文件名及 parse 接口，可以自行增加辅助函数。"""

if __package__:
    from .fol_nonstandard import _SyntaxError, parse as _parse
else:
    from fol_nonstandard import _SyntaxError, parse as _parse


class ParseError(ValueError):
    """错误代码和位置由评测程序读取，说明文字可自行编写。"""

    def __init__(self, position: int, message: str, code: str = "OTHER_ERROR"):
        self.code = code
        self.position = position
        super().__init__(f"位置 {position}：{message}")


def parse(formula: str) -> str:
    """合法输入返回转换结果，非法输入抛出规定的 ParseError。"""
    try:
        return _parse(formula)
    except _SyntaxError as error:
        raise ParseError(error.position, error.message, error.code) from None
