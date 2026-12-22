"""运行 python parser.py 打印并校验全部内置用例。"""

import argparse
import logging
import sys
from collections import Counter
from pathlib import Path

import jieba

from brain import Brain
from examples import CASES


DICTIONARY = Path(__file__).with_name("lexicon.txt")
POS = {word: tag for word, _, tag in
       (line.split() for line in DICTIONARY.read_text(encoding="utf-8").splitlines()
        if line.strip())}
TOKENIZER = jieba.Tokenizer(str(DICTIONARY))

# (当前状态, 词性) -> (本轮开放的脑区, 投影后的状态)
# MOD 带“的”，ADJ 作表语。按课件将“真”放在谓语位置。
RULES = {
    ("start", "MOD"): ("S_ADJ", "subject"),
    ("start", "N"): ("SUBJ", "predicate"),
    ("subject", "N"): ("SUBJ", "predicate"),
    ("predicate", "ADV"): ("ADVERB", "verb"),
    ("predicate", "COP"): ("VERB", "object"),
    ("predicate", "DEG"): ("VERB", "complement"),
    ("predicate", "VT"): ("VERB", "object"),
    ("predicate", "VI"): ("VERB", "end"),
    ("verb", "VT"): ("VERB", "object"),
    ("verb", "VI"): ("VERB", "end"),
    ("complement", "ADJ"): ("P_ADJ", "after_complement"),
    ("after_complement", "ADJ"): ("P_ADJ", "after_complement"),
    ("object", "CL"): ("CL", "after_classifier"),
    ("object", "MOD"): ("O_ADJ", "noun"),
    ("object", "N"): ("OBJ", "end"),
    ("after_classifier", "MOD"): ("O_ADJ", "noun"),
    ("after_classifier", "N"): ("OBJ", "end"),
    ("noun", "N"): ("OBJ", "end"),
}
ACCEPTING_STATES = {"end", "after_complement"}

# 只指定允许连接的脑区。主宾修饰语分区以避免相互覆盖。
READOUT = {
    "VERB": (("SUBJ", "SUBJ"), ("ADVERB", "ADVERB"),
             ("OBJ", "OBJ"), ("P_ADJ", "ADJ")),
    "SUBJ": (("S_ADJ", "ADJ"),),
    "OBJ": (("CL", "CL"), ("O_ADJ", "ADJ")),
}
PEERS = {}
for parent, children in READOUT.items():
    for child, _ in children:
        PEERS.setdefault(parent, []).append(child)
        PEERS.setdefault(child, []).append(parent)


def read_out(brain, rules=READOUT):
    dependencies = []

    def visit(area, neurons):
        head = brain.get_word(area, neurons)
        if head is None:
            raise RuntimeError(f"{area} 投影到 LEX 的重合度不足")
        for child, relation in rules.get(area, ()):
            recalled = brain.recall(area, neurons, child)
            if recalled is not None:
                dependent = visit(child, recalled)
                dependencies.append((head, dependent, relation))
        return head

    visit("VERB", brain.active["VERB"])
    return dependencies


def parse(sentence):
    text = sentence.strip().rstrip("。！？!? .")
    words = [w for w in TOKENIZER.cut(text, HMM=False) if not w.isspace()]
    brain = Brain(POS)
    state = "start"
    readout_rules = READOUT.copy()
    complement_count = 0
    for word in words:
        if word not in POS:
            raise ValueError(f"词表未收录「{word}」")
        rule = RULES.get((state, POS[word]))
        if rule is None:
            raise ValueError(f"状态 {state} 无法接收「{word}」({POS[word]})")
        role, state = rule
        area = role
        if role == "P_ADJ":
            # 每个形容词单独形成神经集，读出时仍由谓语投影。
            complement_count += 1
            if complement_count > 1:
                area = f"P_ADJ_{complement_count}"
                readout_rules["VERB"] += ((area, "ADJ"),)
        brain.encode(word, area, PEERS[role])
    if state not in ACCEPTING_STATES:
        raise ValueError(f"句子不完整，当前状态为 {state}")
    result = read_out(brain, readout_rules)
    if len(result) != len(words) - 1:
        raise RuntimeError("依赖树未覆盖所有词")
    return result


def main():
    cli = argparse.ArgumentParser(description="中文依赖解析器。无参数时打印并校验全部内置用例。")
    cli.add_argument("sentences", metavar="句子", nargs="*", help="待解析的中文句子，可传入多个")
    args = cli.parse_args()
    jieba.setLogLevel(logging.WARNING)
    cases = [(sentence, None) for sentence in args.sentences] if args.sentences else CASES.items()

    passed = 0
    for sentence, expected in cases:
        print(sentence)
        try:
            dependencies = parse(sentence)
        except (ValueError, RuntimeError) as error:
            print(f"  解析失败：{error}")
            continue

        for head, dependent, label in dependencies:
            print(f"  ({head}, {dependent}, {label})")
        if expected is not None and Counter(dependencies) != Counter(expected):
            print(f"  校验失败，预期依赖：{expected}")
            continue
        passed += 1

    if not args.sentences:
        print(f"\n内置用例通过 {passed}/{len(cases)}")
    return int(passed != len(cases))


if __name__ == "__main__":
    sys.exit(main())
