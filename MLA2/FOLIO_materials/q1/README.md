# 一阶逻辑公式解析与 Z3Py 转换

## 1. 任务

编写一个解析器，将一阶逻辑公式字符串转换为 Z3Py 风格的字符串。标准题只做字符串转换；第 7 部分提供优先级解析、错误定位和 Z3 求解三个挑战题。

## 2. 标准输入

项表示论域中的对象，递归定义如下。

```text
项 t ::=
    变量
  | 常量
  | 函数名(t1, ..., tn)
```

例如 `x`、`a`、`f(x)` 和 `f(g(x,a))` 都是项。

标准输入是形如以下文法的公式。其中 `φ`、`ψ` 表示公式，`t1`、`t2` 等表示项，`x` 表示变量。

```text
公式 φ ::=
    谓词名(t1, ..., tn)
  | (t1 = t2)
  | (¬φ)
  | (φ ∧ ψ)
  | (φ ∨ ψ)
  | (φ → ψ)
  | (φ ↔ ψ)
  | (∀x. φ)
  | (∃x. φ)
```

标准题输入保证合法，完整保留文法中的括号，每个量词绑定一个变量，所有变量均有量词绑定。函数和谓词至少有一个参数。标准题无需处理运算符优先级或检查错误。

名称以英文字母或下划线开头，后续可含数字，区分大小写。括号、逗号和点号使用半角字符，记号之间允许空白。

## 3. 标准输出

标准输出是符合以下文法的字符串。项的结构保持一致，变量、常量、函数和谓词的名称原样保留，无需建立符号表或声明对象。

```text
项 T ::=
    变量
  | 常量
  | 函数名(T1, ..., Tn)

公式 F ::=
    谓词名(T1, ..., Tn)
  | (T1 == T2)
  | Not(F)
  | And(F, G)
  | Or(F, G)
  | Implies(F, G)
  | (F == G)
  | ForAll([x], F)
  | Exists([x], F)
```

其中 `F`、`G` 表示转换后的公式字符串。`(T1 == T2)` 对应项相等，`(F == G)` 对应两个公式逻辑等价。转换时保留输入公式的递归结构、子式顺序和变量名称。

## 4. 参考标准输入与输出

以下例子中，`a`、`b` 为常量，`P`、`Q` 为一元谓词，`R` 为二元谓词，`S` 为三元谓词，`f` 为一元函数，`g` 为二元函数。两列分别展示输入字符串和输出字符串的内容。

| 标准输入                                                | 标准输出                                                                           |
| ------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `P(a)`                                                | `P(a)`                                                                           |
| `((P(a) ∧ (¬Q(b))) ∨ R(a,b))`                      | `Or(And(P(a), Not(Q(b))), R(a, b))`                                              |
| `(∀x. (P(x) → Q(x)))`                               | `ForAll([x], Implies(P(x), Q(x)))`                                               |
| `(∃x. (P(x) ∧ R(x,a)))`                             | `Exists([x], And(P(x), R(x, a)))`                                                |
| `(∀x. (∃y. R(x,y)))`                                | `ForAll([x], Exists([y], R(x, y)))`                                              |
| `(∃y. (∀x. R(x,y)))`                                | `Exists([y], ForAll([x], R(x, y)))`                                              |
| `(∀x. (∀y. (∀z. ((R(x,y) ∧ R(y,z)) → R(x,z)))))` | `ForAll([x], ForAll([y], ForAll([z], Implies(And(R(x, y), R(y, z)), R(x, z)))))` |
| `(∃x. (P(x) ∧ (∀y. (P(y) → (y = x)))))`           | `Exists([x], And(P(x), ForAll([y], Implies(P(y), (y == x)))))`                   |
| `(∀x. ((f(g(x,a)) = b) → R(x,f(x))))`               | `ForAll([x], Implies((f(g(x, a)) == b), R(x, f(x))))`                            |
| `(∀x. (P(x) ↔ (∃y. (Q(y) ∧ S(x,y,g(x,y))))))`     | `ForAll([x], (P(x) == Exists([y], And(Q(y), S(x, y, g(x, y))))))`                |

## 5. 提交结构、标准接口与通过条件

使用 `q1/` 中的四个模板，完成后将整个 `q1/` 随本作业完整材料一并提交，不单独提交 `submission.zip`。四个文件的名称和入口函数固定如下。

```text
q1/
├── fol_standard.py      # 标准题，parse(formula)
├── fol_nonstandard.py   # 挑战题 7.1，parse(formula)
├── fol_invalid.py       # 挑战题 7.2，parse(formula)
└── fol_z3.py            # 挑战题 7.3，prove(premises, conclusion, timeout_ms)
```

四个文件均须保留。未完成的题目保留模板默认返回值，字符串接口返回 `""`，Z3 接口返回 `None`，相应用例按未通过计分。评测统一调用所有接口，无需另行说明完成了哪些挑战题。

可以自行增加辅助函数或辅助文件，并一并提交。文件间可以复用代码，但须保留以上入口。标准题的接口如下。

```python
def parse(formula: str) -> str:
    return ""  # 在此实现字符串转换
```

标准题评测调用 `fol_standard.py` 中的 `parse(formula)`，检查返回的字符串。

例如，调用 `parse("(∀x. (P(x) → Q(x)))")`，应返回字符串 `"ForAll([x], Implies(P(x), Q(x)))"`。

评分时，去掉返回字符串和标准输出中的所有空白字符，再进行完全匹配。判定方式如下。

```python
actual = parse(source)
passed = "".join(actual.split()) == "".join(expected.split())
```

匹配成功即通过该用例。按输入结构逐层转换，保留名称和子式顺序；等号和双条件保留外层括号，每个量词单独转换为一层 `ForAll` 或 `Exists`。

## 6. 得分说明

本题满分记为 `S`。标准输入共 100 个测试用例，按通过比例计分。若有 `n1` 个用例未通过，则基础得分为 `S × (100 − n1) / 100`，失分为 `L = S × n1 / 100`。

未获得满分的同学，可以通过第 7 部分的挑战题补分。各题均以标准输入部分的失分 `L` 为补分基数，按各自的用例通过比例计算。

- 非标准合法输入共 50 个用例，通过 `n2` 个，补分为 `L × n2 / 50`。
- 非法输入共 20 个用例，通过 `n3` 个，补分为 `L × n3 / 20`。
- Z3 求解共 10 个用例，通过 `n4` 个，补分为 `L × n4 / 10`。

三项补分可以累计，累计补分最多为 `L`。未完成的挑战题按通过 0 个用例计算。因此，最终得分为

```text
最终得分 = min(S, S − L + L × (n2 / 50 + n3 / 20 + n4 / 10))
```

例如，满分为 100 分，标准输入通过 80 个用例，基础得分为 80 分。再通过 25 个非标准合法输入用例，可补 10 分；再通过 10 个非法输入用例，可再补 10 分，最终为 100 分。

任意一道挑战题的全部用例通过，即可补齐标准输入部分的失分。标准输入部分已获满分的同学，完成挑战题不再额外加分。

## 7. 挑战题

### 7.1 非标准合法输入

标准输入通过完整的括号确定公式结构，无需关心联结词的优先级。现在允许省略不必要的括号，优先级从高到低依次为 `¬、∀、∃`（前三者同级）、`∧`、`∨`、`→`、`↔`。

括号可以改变默认的组合顺序。连续的 `∧`、`∨`、`↔` 按左结合处理，例如 `P(a) ∧ Q(a) ∧ R(a,b)` 表示 `((P(a) ∧ Q(a)) ∧ R(a,b))`。连续的 `→` 按右结合处理，例如 `P(a) → Q(a) → R(a,b)` 表示 `(P(a) → (Q(a) → R(a,b)))`。

否定和量词作用于紧随其后的一个原子公式、带括号的公式或以否定、量词开头的公式。例如 `∀x. P(x) → Q(a)` 表示 `((∀x. P(x)) → Q(a))`；若要让量词覆盖整个蕴含式，应写成 `∀x. (P(x) → Q(a))`。

等式作为原子公式整体处理，可以写成 `f(a) = b`。谓词和函数的参数括号、参数之间的逗号仍须保留，也允许保留多余的分组括号。

量词后的点号可以省略。若变量名后紧接另一个名称，两者之间须有空白，例如 `∀x P(x)`；`∀xP(x)` 会把 `xP` 读作一个名称。

| 非标准合法输入               | 对应的标准输入                     |
| ---------------------------- | ---------------------------------- |
| `¬P(a) ∨ Q(a) ∧ R(a,b)` | `((¬P(a)) ∨ (Q(a) ∧ R(a,b)))` |
| `P(a) → Q(a) → R(a,b)`   | `(P(a) → (Q(a) → R(a,b)))`     |
| `∀x. ∃y. R(x,y)`         | `(∀x. (∃y. R(x,y)))`           |
| `∀x. (P(x) → Q(x))`      | `(∀x. (P(x) → Q(x)))`          |
| `∀x P(x)`                 | `(∀x. P(x))`                    |
| `∀x(P(x) → Q(x))`        | `(∀x. (P(x) → Q(x)))`          |
| `∀x∃y R(x,y)`            | `(∀x. (∃y. R(x,y)))`           |
| `¬f(a) = b`               | `(¬(f(a) = b))`                 |

在 `fol_nonstandard.py` 中实现 `parse(formula) -> str`，处理上述合法输入，按优先级和结合方向输出第 3 部分规定的字符串。多余的分组括号不进入输出，判定仍采用第 5 部分的去空白完全匹配。

### 7.2 非法输入

在 `fol_invalid.py` 中实现 `parse(formula) -> str`，沿用 7.1 的语法，识别非法输入并报告错误位置和原因。本题检查语法结构，例如缺少参数、公式或括号。

| 非法输入          | 应识别的问题                                    |
| ----------------- | ----------------------------------------------- |
| `P()`           | 参数列表为空，括号内缺少一个项。                |
| `P(a) ∨ f`     | 第二个析取支 `f` 是单独的名称，不能构成公式。 |
| `P(a) ∧`       | 合取符号后缺少公式。                            |
| `R(a,,b)`       | 两个逗号之间缺少参数。                          |
| `∀. P(a)`      | 全称量词后缺少变量名。                          |
| `∀x`           | 量词变量后缺少公式。                            |
| `(P(a) ∨ Q(a)` | 缺少匹配的右括号。                              |

本题的 20 个用例只测试以下六类语法错误，其他错误统一归为 `OTHER_ERROR`。

| 错误代码              | 含义                                                                         |
| --------------------- | ---------------------------------------------------------------------------- |
| `MISSING_TERM`      | 应出现项的位置缺少项，例如 `P()`、`R(a,,b)`、`a =`。                   |
| `MISSING_FORMULA`   | 应出现公式的位置缺少公式或不能构成公式，例如 `P(a) ∧`、`P(a) ∨ f`。    |
| `MISSING_VARIABLE`  | 量词后缺少合法变量名，例如 `∀. P(a)`。                                    |
| `MISSING_RPAREN`    | 缺少预期的右括号，例如 `(P(a) ∨ Q(a)`。                                   |
| `UNEXPECTED_TOKEN`  | 已读完一个公式后还有多余记号，例如 `P(a))`、`P(a) Q(a)`、`a = b = c`。 |
| `INVALID_CHARACTER` | 出现文法不支持的字符，例如全角括号。                                         |

非法输入时，`parse` 抛出 `ValueError` 的子类，提供 `code` 和 `position` 两个属性。可以使用以下定义，说明文字可自行编写。

```python
class ParseError(ValueError):
    def __init__(self, position: int, message: str, code: str = "OTHER_ERROR"):
        self.code = code
        self.position = position
        super().__init__(f"位置 {position}：{message}")
```

`position` 为原始输入中出错记号的字符下标，从 0 开始，包含空白。缺少项、公式或变量时，定位到本应出现该内容的记号；裸名称不能构成公式时，定位到该名称的开头。若在输入末尾发现缺失内容，位置为原始字符串长度。

例如 `P()` 应抛出 `ParseError(2, "缺少参数", "MISSING_TERM")`。异常类型、错误代码和位置均符合标准答案即通过该用例，说明文字不参与比较。测试用例只针对明确的错误，未知代码、普通运行异常及其他错误归为 `OTHER_ERROR`，不能替代上述六类错误。

### 7.3 引入 Z3 求解器

在 `fol_z3.py` 中实现 Z3 版本，在递归解析时声明符号并直接构造 Z3 表达式。这里的 `parse` 返回 `z3.BoolRef`；标准题及 7.1、7.2 的 `parse` 仍返回字符串。

可以基于标准题、7.1 非标准合法输入或 7.2 非法输入检查版本实现，后两种版本也兼容标准合法输入。本题所有测试用例保证输入符合标准文法，且各符号的类别和参数个数一致。

先看一个例子。已知前提 `(∀x. P(x))` 和 `(∀x. (P(x) → Q(x)))`，证明结论 `(∀x. Q(x))`。

证明时，将前提和结论的否定一起加入求解器。如果它们不可满足，即返回 `unsat`，就说明不存在前提成立而结论不成立的情况，因此前提推出结论。可参考 [Z3Py 官方教程](<https://microsoft.github.io/z3guide/programming/Z3%20Python/Introduction/>)。

安装 `z3-solver` 后，可以运行以下程序。

```python
import z3


def main() -> None:
    # 声明论域、量词使用的变量和两个一元谓词。
    domain = z3.DeclareSort("D")
    x = z3.Const("x", domain)
    P = z3.Function("P", domain, z3.BoolSort())
    Q = z3.Function("Q", domain, z3.BoolSort())

    # 两条前提与待证明的结论都显式包含全称量词。
    premises = [
        z3.ForAll([x], P(x)),
        z3.ForAll([x], z3.Implies(P(x), Q(x))),
    ]
    conclusion = z3.ForAll([x], Q(x))

    solver = z3.Solver()
    solver.set(timeout=5000)  # 单位为毫秒
    solver.add(*premises)
    solver.add(z3.Not(conclusion))

    result = solver.check()
    print(result)
    if result == z3.unsat:
        print("前提推出结论。")
    elif result == z3.sat:
        print("前提不能推出结论，反例模型如下。")
        print(solver.model())
    else:
        print("求解器未能确定结果。")
        print(solver.reason_unknown())


if __name__ == "__main__":
    main()
```

该程序的输出如下。

```text
unsat
前提推出结论。
```

实现以下通用接口。`premises` 为前提公式字符串列表，`conclusion` 为结论公式字符串，`timeout_ms` 为求解超时毫秒数。可以按需定义辅助函数。

```python
from dataclasses import dataclass
import z3


@dataclass
class ProofResult:
    status: str                       # "unsat"、"sat" 或 "unknown"
    model: z3.ModelRef | None = None  # sat 时返回反例模型
    reason: str | None = None        # unknown 时返回原因


def prove(
    premises: list[str],
    conclusion: str,
    timeout_ms: int = 5000,
) -> ProofResult | None:
    # 实现后返回 ProofResult；未完成时保留 None。
    return None
```

评测统一调用 `fol_z3.py` 中的 `prove` 并检查返回结果，例如下面的用例应返回 `unsat`。

```python
premises = ["(∀x. P(x))", "(∀x. (P(x) → Q(x)))"]
conclusion = "(∀x. Q(x))"

result = prove(premises, conclusion)
assert result.status == "unsat"
```

所有公式使用同一个论域，共享常量、函数和谓词声明。根据使用位置区分函数与谓词，按参数个数声明，并正确处理量词绑定及同名变量遮蔽。可给 `parse` 增加符号表参数以共享声明。

完成实现后，`prove` 返回的结果对象包含 `status` 字段，取值为 `unsat`（前提推出结论）、`sat`（存在反例）或 `unknown`（尚未确定）。`sat` 时提供反例模型，`unknown` 时保留原因。测试按推导结果判定；返回 `unknown` 不代表推导成立，也不自动通过用例。含量词的公式可能得到 `unknown`。[Z3Py 官方教程](<https://microsoft.github.io/z3guide/programming/Z3%20Python/Introduction/>)

## 8. 公开测试、运行与报告

本目录的 `test_public.py` 保留第4节的10个公开示例，统一调用 `fol_standard.py` 中的 `parse(formula)`。从材料根目录运行：

```bash
python q1/test_public.py
```

生成 `q1/test_results.json` 和 `q1/test_results.txt`。未完成时显示 FAIL 是正常现象。10个公开示例仅用于自查，不等同于100个标准评测用例。完整评测集与教师参考实现不在学生包中，不能为示例写死答案。

基础题和字符串挑战题仅依赖Python标准库；Z3挑战题需安装z3-solver。四个模板文件均须保留，挑战题可选，未完成时保留默认返回值。允许跨文件复用实现，新增辅助模块应一并提交。

在整份作业的 `report.pdf` 第一问中说明解析思路、主要模块、10个公开示例结果，以及已完成挑战题的实现与自测情况。第二、三问仍按各自要求完成；最终提交包含q1、q2和report.pdf的完整作业压缩包。
