"""运行 python3 parser.py 打印课件示例，或在命令行传入一个或多个句子。"""

import sys
from pathlib import Path

import jieba

from brain import Brain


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
    ("complement", "ADJ"): ("P_ADJ", "end"),
    ("object", "CL"): ("CL", "after_classifier"),
    ("object", "MOD"): ("O_ADJ", "noun"),
    ("object", "N"): ("OBJ", "end"),
    ("after_classifier", "MOD"): ("O_ADJ", "noun"),
    ("after_classifier", "N"): ("OBJ", "end"),
    ("noun", "N"): ("OBJ", "end"),
}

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


def read_out(brain):
    dependencies = []

    def visit(area, neurons):
        head = brain.get_word(area, neurons)
        if head is None:
            raise RuntimeError(f"{area} 投影到 LEX 的重合度不足")
        for child, relation in READOUT.get(area, ()):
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
    for word in words:
        if word not in POS:
            raise ValueError(f"词表未收录「{word}」")
        rule = RULES.get((state, POS[word]))
        if rule is None:
            raise ValueError(f"状态 {state} 无法接收「{word}」({POS[word]})")
        area, next_state = rule
        brain.encode(word, area, PEERS[area])
        state = next_state
    if state != "end":
        raise ValueError(f"句子不完整，当前状态为 {state}")
    result = read_out(brain)
    if len(result) != len(words) - 1:
        raise RuntimeError("依赖树未覆盖所有词")
    return result


EXAMPLES = (
    "我红温了", "我无可奈何地红温了",
    "我并非人类", "我踢球",
    "你真善良",
    "愚蠢的我并非人类", "愚蠢的我踢球",
    "我并非愚蠢的人类", "我踢硬邦邦的球",
    "聪明的我并非愚蠢的人类", "愚蠢的我踢硬邦邦的球",
    "愚蠢的我愤怒地踢一颗硬邦邦的球",
)


if __name__ == "__main__":
    failed = False
    for sentence in sys.argv[1:] or EXAMPLES:
        print(sentence)
        try:
            for head, dependent, label in parse(sentence):
                print(f"  ({head}, {dependent}, {label})")
        except (ValueError, RuntimeError) as error:
            print(f"  解析失败：{error}")
            failed = True
    sys.exit(int(failed))
