"""在仓库根目录运行 python -m unittest discover -s Lab3 -v。"""

import unittest

from examples import CASES
from parser import parse


class ParserTests(unittest.TestCase):
    def test_demo_sentences(self):
        for sentence, expected in CASES.items():
            with self.subTest(sentence=sentence):
                self.assertCountEqual(parse(sentence), expected)

    def test_spaces_and_final_punctuation(self):
        self.assertCountEqual(parse(" 你 真 温柔 善良 大度！？ "), CASES["你真温柔善良大度"])

    def test_invalid_sentences(self):
        for sentence, message in (
            ("", "句子不完整"),
            ("我踢", "句子不完整"),
            ("你真", "句子不完整"),
            ("我吃梨", "词表未收录"),
            ("我红温了球", "无法接收"),
            ("你真温柔球", "无法接收"),
        ):
            with self.subTest(sentence=sentence):
                with self.assertRaisesRegex(ValueError, message):
                    parse(sentence)


if __name__ == "__main__":
    unittest.main()
