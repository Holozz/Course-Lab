"""简化的集合演算模拟器，并且每个句法脑区只保存一个神经集。"""

import numpy as np


class Brain:
    def __init__(self, words, seed=42, k=32, p=0.3, beta=0.5, rounds=16):
        self.k, self.p, self.beta, self.rounds = k, p, beta, rounds
        self.rng = np.random.default_rng(seed)
        self.words = tuple(words)
        self.lex = {word: np.arange(i * k, (i + 1) * k)
                    for i, word in enumerate(self.words)}
        self.active = {}
        self.weights = {}

    def size(self, area):
        return self.k * (len(self.words) if area == "LEX" else 12)

    def fiber(self, source, target):
        key = (source, target)
        if key not in self.weights:
            shape = (self.size(source), self.size(target))
            self.weights[key] = (self.rng.random(shape) < self.p).astype(np.float32)
        return self.weights[key]

    def winners(self, inputs):
        return np.argpartition(inputs, -self.k)[-self.k:]

    def encode(self, word, area, peers):
        """这一轮只开放 LEX、已激活的关联脑区和新脑区之间的双向纤维。"""
        if area in self.active:
            raise ValueError(f"脑区 {area} 已占用")
        self.active["LEX"] = self.lex[word]
        sources = ["LEX", *(peer for peer in peers if peer in self.active)]
        # 遏制来源神经集，让新脑区按输入强度竞争，首轮后加入区内反馈
        for _ in range(self.rounds):
            old = self.active.get(area)
            inputs = sum(self.fiber(src, area)[self.active[src]].sum(axis=0)
                         for src in sources)
            if old is not None:
                inputs += self.fiber(area, area)[old].sum(axis=0)
            new = self.winners(inputs)
            for src in sources:
                fixed = self.active[src]
                self.fiber(src, area)[np.ix_(fixed, new)] *= 1 + self.beta
                if old is not None:
                    self.fiber(area, src)[np.ix_(old, fixed)] *= 1 + self.beta
            if old is not None:
                self.fiber(area, area)[np.ix_(old, new)] *= 1 + self.beta
            self.active[area] = new

    def recall(self, source, neurons, target):
        """只读投影。未开放过的纤维不参与读出。"""
        weights = self.weights.get((source, target))
        if weights is None:
            return None
        return self.winners(weights[neurons].sum(axis=0))

    def get_word(self, area, neurons):
        recalled = self.recall(area, neurons, "LEX")
        if recalled is None:
            return None
        counts = np.bincount(recalled // self.k, minlength=len(self.words))
        best = counts.argmax()
        return self.words[best] if counts[best] >= 0.7 * self.k else None
