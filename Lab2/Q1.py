from collections import deque
from dataclasses import dataclass


# @dataclass 根据下面的字段生成构造方法，方便用 DFA(...) 定义自动机。
@dataclass
class DFA:
    # Q：所有状态的集合，例如 {"A", "B"}。
    states: set[str]
    # Σ：可以读入的符号集合，例如 {"0", "1"}。
    alphabet: set[str]
    # δ：用 (当前状态, 输入符号) 查找下一状态。
    transitions: dict[tuple[str, str], str]
    # q₀：尚未读入任何符号时所在的初态。
    start: str
    # F：接受状态的集合。输入读完时，停在其中就接受。
    accepting: set[str]


def equivalent(first: DFA, second: DFA) -> bool:
    # 两台 DFA 同步读取同一个符号，因此这里要求使用共同的字母表。
    if first.alphabet != second.alphabet:
        raise ValueError("两台 DFA 必须使用相同的字母表")

    # 乘积自动机的初态由两台 DFA 的初态组成，对应空串。
    start_pair = (first.start, second.start)
    # queue 保存待检查的状态对，visited 记录已经入队的状态对。
    queue = deque([start_pair])
    visited = {start_pair}

    while queue:
        p, q = queue.popleft()

        # 当前状态对对应两台 DFA 读完同一个串的位置。
        # 恰好一台停在接受状态时，这个串就是二者不等价的反例。
        if (p in first.accepting) != (q in second.accepting):
            return False

        # 对每种符号，两台 DFA 同时各走一步，得到一个后继状态对。
        for symbol in first.alphabet:
            next_pair = (
                first.transitions[(p, symbol)],
                second.transitions[(q, symbol)],
            )
            # 入队时立即标记，避免自环或不同路径导致重复入队。
            if next_pair not in visited:
                visited.add(next_pair)
                queue.append(next_pair)

    # 所有可达状态对的接受结果一致，因此两个 DFA 识别同一种语言。
    return True


alphabet = {"0", "1"}

# 课件反例：初态 A 拒绝空串，初态 C 接受空串。
dfa_a = DFA(
    states={"A", "B"}, alphabet=alphabet, start="A", accepting={"B"},
    transitions={
        ("A", "0"): "A", ("A", "1"): "B",
        ("B", "0"): "A", ("B", "1"): "A",
    },
)
dfa_b = DFA(
    states={"C", "D"}, alphabet=alphabet, start="C", accepting={"C"},
    transitions={
        ("C", "0"): "D", ("C", "1"): "C",
        ("D", "0"): "D", ("D", "1"): "C",
    },
)

# 自构正例：两台 DFA 都接受以 1 结尾的二进制串。
# 第一台用 T 表示结尾是 1，第二台用 Y、Z 区分末尾连续 1 的数量。
dfa_c = DFA(
    states={"N", "T"}, alphabet=alphabet, start="N", accepting={"T"},
    transitions={
        ("N", "0"): "N", ("N", "1"): "T",
        ("T", "0"): "N", ("T", "1"): "T",
    },
)
dfa_d = DFA(
    states={"X", "Y", "Z"}, alphabet=alphabet, start="X", accepting={"Y", "Z"},
    transitions={
        ("X", "0"): "X", ("X", "1"): "Y",
        ("Y", "0"): "X", ("Y", "1"): "Z",
        ("Z", "0"): "X", ("Z", "1"): "Z",
    },
)

print("课件反例", "等价" if equivalent(dfa_a, dfa_b) else "不等价")
print("自构正例", "等价" if equivalent(dfa_c, dfa_d) else "不等价")
