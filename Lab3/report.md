---
cssclasses:
---
<div class="cover">
  <h1>《形式语言与自动机》实验报告</h1>
  <h2>Lab 3 任务二 · 中文依赖解析器</h2>
</div>

<div style="page-break-after: always;"></div>

---

## 一、实验目的

1. 将基于集合演算的依赖解析器迁移到中文，处理连续汉字的分词、词性识别及句法角色分配
2. 用有限状态控制各词投影时开放的脑区和纤维，通过神经集之间的连接保存依赖关系，从谓语出发读出依赖树
3. 覆盖课程设计规定的 7 类句式和连续形容词加分项，逐句核对支配词、从属词、关系标签及出现次数

## 二、实验内容

### 2.1 实验环境与运行步骤

实验环境为 Windows、Python 3.12，依赖为 NumPy 和 jieba（版本分别为 1.26.4 和 0.42.1）

在根目录 `Lab3/` 下依次执行以下命令，第一行安装依赖，第二行一次性输出全部样例并校验结果，第三行单独解析指定句子，第四行运行自动化测试

```powershell
# cd Lab3
python -m pip install -r requirements.txt
python parser.py
python parser.py "你真温柔善良大度"
python -m unittest
```

### 2.2 支持的句式与依赖约定

括号内为可选成分，沿用课件的句式分类，将“并非、是”和“真、很”放在谓语位置，前一组接名词性宾语，后一组接形容词

| 类别   | 句式                                                             | 输入示例                       |
| ------ | ---------------------------------------------------------------- | ------------------------------ |
| 1      | 主语＋（副词）＋不及物动词                                       | 我无可奈何地红温了             |
| 2      | 主语＋表语或及物动词＋宾语                                       | 我并非人类、我踢球             |
| 3      | 主语＋表语＋形容词                                               | 你真善良                       |
| 4      | 形容词＋主语＋表语或及物动词＋宾语                               | 愚蠢的我并非人类               |
| 5      | 主语＋表语或及物动词＋形容词＋宾语                               | 我踢硬邦邦的球                 |
| 6      | 形容词＋主语＋表语或及物动词＋形容词＋宾语                       | 聪明的我并非愚蠢的人类         |
| 7      | （形容词）＋主语＋（副词）＋及物动词＋（量词）＋（形容词）＋宾语 | 愚蠢的我愤怒地踢一颗硬邦邦的球 |
| 加分项 | 主语＋表语＋连续多个形容词                                       | 你真温柔善良大度               |

每条依赖写作 `(支配词, 从属词, 关系)`，例如 `(踢, 球, OBJ)` 表示“球”作“踢”的宾语，`(球, 一颗, CL)` 表示“一颗”修饰“球”

### 2.3 对论文解析器的重构思路

论文解析器逐词激活 LEX 中的神经集，利用投影前后的词性规则控制脑区与纤维的抑制状态，最后从谓语递归读出依赖。本实验依据课件第 18—25 页介绍的流程，针对限定句式重写了词性控制和模拟过程

| 环节       | 实现与取舍                                                                                                                   |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------- |
| 词汇输入   | 中文词间缺少空格，使用 lexicon.txt 同时提供分词词典和词性映射，将“愚蠢的”“愤怒地”“一颗”各作为一个词处理                |
| 投影控制   | parser.py 用当前状态和词性选出目标脑区及后继状态，PEERS 限定本轮允许连接的邻区，将多种抑制因子的开关操作简化为按轮选择参与者 |
| 神经集形成 | brain.py 按需建立有向权重矩阵，固定已有来源神经集，只有新脑区参与本轮胜者竞争，每个句法脑区保存一个神经集                    |
| 修饰关系   | 主语定语与宾语定语分区保存，连续形容词按出现顺序扩展脑区，避免同一脑区重复写入                                               |
| 依赖读出   | READOUT 规定可遍历的父子关系及标签，沿已建立的纤维投影，再投回 LEX 恢复词面，examples.py 中的预期答案仅用于输出校验          |

### 2.4 分词与词性规则

词表一共有 37 项，每行记录了词面、词频和词性。分词时会关闭 HMM，去除句末的标点和空白，再根据词面查表。每个句子新建一个 Brain，从 start 开始

```python
def parse(sentence):
    text = sentence.strip().rstrip("。！？!? .")
    words = [w for w in TOKENIZER.cut(text, HMM=False) if not w.isspace()]
    brain = Brain(POS)
    state = "start"
```

同一词性在不同位置承担不同角色，例如“我踢球”中“我”和“球”均标记为 N，读到“我”时处于 start，读到“球”时处于 object，分别写入 SUBJ 和 OBJ

| 词性 | 当前状态 → 目标脑区 → 后继状态                                 | 设计依据                                   |
| ---- | ---------------------------------------------------------------- | ------------------------------------------ |
| N    | start 或 subject → SUBJ → predicate                            | 句首名词或主语定语后的名词充当主语         |
| N    | object、after_classifier 或 noun → OBJ → end                   | 宾语可以直接出现，也可以跟在量词或定语后   |
| MOD  | start → S_ADJ → subject                                        | 句首带“的”的修饰语等待主语               |
| MOD  | object 或 after_classifier → O_ADJ → noun                      | 动词或量词后的定语等待宾语                 |
| ADV  | predicate → ADVERB → verb                                      | 先保存副词，等动词出现时建立联系           |
| VI   | predicate 或 verb → VERB → end                                 | 不及物动词可以结束句子                     |
| VT   | predicate 或 verb → VERB → object                              | 及物动词要求后续宾语                       |
| COP  | predicate → VERB → object                                      | “并非、是”后接名词性成分                 |
| DEG  | predicate → VERB → complement                                  | “真、很”后至少接一个形容词               |
| ADJ  | complement 或 after_complement → P_ADJ 系列 → after_complement | 接受一个或多个并列形容词                   |
| CL   | object → CL → after_classifier                                 | 量词后可接定语或直接接名词，量词依附于宾语 |

读完输入时仅 end 和 after_complement 可接受。“你真”停在 complement，缺少形容词。“我踢一颗”会停在 after_classifier，缺少宾语

### 2.5 关键代码与执行过程

#### 1. 根据词性选择投影目标

```python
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
```

RULES 的键为当前状态与词性的二元组，返回值给出本轮角色和下一轮状态。程序在调用 encode 前完成解包，后继状态在读取下一个词时生效

比如“你真温柔善良大度”，三个形容词分别占用 P_ADJ、P_ADJ_2、P_ADJ_3，都会通过 PEERS 中的 P_ADJ 规则与 VERB 连接。每句在 READOUT 的副本中追加读出路径，下一句重新从基础规则开始

#### 2. 通过投影和权重更新形成神经集

LEX 为每个词预留 32 个互不重叠的神经元，共 1184 个，句法脑区各含 384 个神经元。默认随机种子为 42，每条有向突触以 0.3 的概率建立，初始权重为 1，未连接位置为 0

```python
self.active["LEX"] = self.lex[word]
sources = ["LEX", *(peer for peer in peers if peer in self.active)]
# 钳制来源神经集，新脑区按输入强度竞争。首轮后加入区内反馈。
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
```

每个词执行 16 轮投影，sources 包含 LEX 和已激活的允许邻区。权重矩阵的行对应源神经元，列对应目标神经元，选出源区放电行并按列求和，得到各目标神经元接收的输入

首轮由外部输入选出输入最大的 32 个神经元，后续轮次叠加本区上一轮胜者的反馈。np.ix_ 选出源、目标神经集之间的权重子矩阵，已有突触权重乘以 1.5，原值为 0 的位置仍为 0。反向更新使用上一轮的 old 与固定来源 fixed，使新脑区能够在读出时向来源脑区投影

#### 3. 跟踪完整句子的投影顺序

以“愚蠢的我愤怒地踢一颗硬邦邦的球”为例，各步均有当前词的 LEX 输入，表中只列额外参与投影的已激活句法脑区

| 输入词   | 状态变化                   | 新脑区 | 已激活邻区      |
| -------- | -------------------------- | ------ | --------------- |
| 愚蠢的   | start → subject           | S_ADJ  | 无              |
| 我       | subject → predicate       | SUBJ   | S_ADJ           |
| 愤怒地   | predicate → verb          | ADVERB | 无              |
| 踢       | verb → object             | VERB   | SUBJ、ADVERB    |
| 一颗     | object → after_classifier | CL     | 无              |
| 硬邦邦的 | after_classifier → noun   | O_ADJ  | 无              |
| 球       | noun → end                | OBJ    | VERB、CL、O_ADJ |

读入“球”前，量词和宾语定语分别保存在 CL 和 O_ADJ。读入“球”时，OBJ 同时接收 VERB、CL 和 O_ADJ 的输入，建立与三个脑区的联系。S_ADJ 只与 SUBJ 连接，读出时“愚蠢的”归到“我”，“硬邦邦的”归到“球”

#### 4. 从谓语递归读出依赖

```python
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
```

visit 从 VERB 开始，对每个允许的子区调用 recall。未建立的纤维返回 None，例如“我踢球”中没有副词，遍历 VERB 时跳过 ADVERB。存在纤维时先递归读出子区的词，再添加父子依赖，因而主语定语的边先于主谓边输出

```python
def get_word(self, area, neurons):
    recalled = self.recall(area, neurons, "LEX")
    if recalled is None:
        return None
    counts = np.bincount(recalled // self.k, minlength=len(self.words))
    best = counts.argmax()
    return self.words[best] if counts[best] >= 0.7 * self.k else None
```

get_word 将当前神经集投回 LEX，神经元编号整除 32 得到所属词块编号，bincount 统计每个词块命中的神经元数。最高命中数至少达到 0.7 × 32，即至少 23 个，才返回对应词，否则由 visit 报告重合度不足

## 三、实验结果

### 3.1 终端输出节选

以下为默认入口中完整句式和加分句的运行记录

```text
愚蠢的我愤怒地踢一颗硬邦邦的球
  (我, 愚蠢的, ADJ)
  (踢, 我, SUBJ)
  (踢, 愤怒地, ADVERB)
  (球, 一颗, CL)
  (球, 硬邦邦的, ADJ)
  (踢, 球, OBJ)
你真温柔善良大度
  (真, 你, SUBJ)
  (真, 温柔, ADJ)
  (真, 善良, ADJ)
  (真, 大度, ADJ)

内置用例通过 34/34
```

### 3.2 全部内置测试用例

默认入口用 Counter 比较实际和预期的依赖三元组，忽略输出先后次序，保留相同三元组出现的次数。下表按程序输出顺序记录，记号“甲→乙（标签）”表示甲支配乙

#### 课件中的不及物动词句、判断句及形容词句

| 编号 | 输入句子               | 实测依赖                                                                    |
| ---- | ---------------------- | --------------------------------------------------------------------------- |
| 1    | 我红温了               | 红温了→我（SUBJ）                                                          |
| 2    | 我无可奈何地红温了     | 红温了→我（SUBJ），红温了→无可奈何地（ADVERB）                            |
| 3    | 我并非人类             | 并非→我（SUBJ），并非→人类（OBJ）                                         |
| 4    | 你真善良               | 真→你（SUBJ），真→善良（ADJ）                                             |
| 5    | 愚蠢的我并非人类       | 我→愚蠢的（ADJ），并非→我（SUBJ），并非→人类（OBJ）                      |
| 6    | 我并非愚蠢的人类       | 并非→我（SUBJ），人类→愚蠢的（ADJ），并非→人类（OBJ）                    |
| 7    | 聪明的我并非愚蠢的人类 | 我→聪明的（ADJ），并非→我（SUBJ），人类→愚蠢的（ADJ），并非→人类（OBJ） |

#### “踢球”句式的 16 种组合

| 编号 | 输入句子                       | 实测依赖                                                                                                    |
| ---- | ------------------------------ | ----------------------------------------------------------------------------------------------------------- |
| 8    | 我踢球                         | 踢→我（SUBJ），踢→球（OBJ）                                                                               |
| 9    | 我踢硬邦邦的球                 | 踢→我（SUBJ），球→硬邦邦的（ADJ），踢→球（OBJ）                                                          |
| 10   | 我踢一颗球                     | 踢→我（SUBJ），球→一颗（CL），踢→球（OBJ）                                                               |
| 11   | 我踢一颗硬邦邦的球             | 踢→我（SUBJ），球→一颗（CL），球→硬邦邦的（ADJ），踢→球（OBJ）                                          |
| 12   | 我愤怒地踢球                   | 踢→我（SUBJ），踢→愤怒地（ADVERB），踢→球（OBJ）                                                         |
| 13   | 我愤怒地踢硬邦邦的球           | 踢→我（SUBJ），踢→愤怒地（ADVERB），球→硬邦邦的（ADJ），踢→球（OBJ）                                    |
| 14   | 我愤怒地踢一颗球               | 踢→我（SUBJ），踢→愤怒地（ADVERB），球→一颗（CL），踢→球（OBJ）                                         |
| 15   | 我愤怒地踢一颗硬邦邦的球       | 踢→我（SUBJ），踢→愤怒地（ADVERB），球→一颗（CL），球→硬邦邦的（ADJ），踢→球（OBJ）                    |
| 16   | 愚蠢的我踢球                   | 我→愚蠢的（ADJ），踢→我（SUBJ），踢→球（OBJ）                                                            |
| 17   | 愚蠢的我踢硬邦邦的球           | 我→愚蠢的（ADJ），踢→我（SUBJ），球→硬邦邦的（ADJ），踢→球（OBJ）                                       |
| 18   | 愚蠢的我踢一颗球               | 我→愚蠢的（ADJ），踢→我（SUBJ），球→一颗（CL），踢→球（OBJ）                                            |
| 19   | 愚蠢的我踢一颗硬邦邦的球       | 我→愚蠢的（ADJ），踢→我（SUBJ），球→一颗（CL），球→硬邦邦的（ADJ），踢→球（OBJ）                       |
| 20   | 愚蠢的我愤怒地踢球             | 我→愚蠢的（ADJ），踢→我（SUBJ），踢→愤怒地（ADVERB），踢→球（OBJ）                                      |
| 21   | 愚蠢的我愤怒地踢硬邦邦的球     | 我→愚蠢的（ADJ），踢→我（SUBJ），踢→愤怒地（ADVERB），球→硬邦邦的（ADJ），踢→球（OBJ）                 |
| 22   | 愚蠢的我愤怒地踢一颗球         | 我→愚蠢的（ADJ），踢→我（SUBJ），踢→愤怒地（ADVERB），球→一颗（CL），踢→球（OBJ）                      |
| 23   | 愚蠢的我愤怒地踢一颗硬邦邦的球 | 我→愚蠢的（ADJ），踢→我（SUBJ），踢→愤怒地（ADVERB），球→一颗（CL），球→硬邦邦的（ADJ），踢→球（OBJ） |

#### 自拟换词与修饰关系测试

| 编号 | 输入句子               | 实测依赖                                                                    |
| ---- | ---------------------- | --------------------------------------------------------------------------- |
| 24   | 小猫飞快地跑了         | 跑了→小猫（SUBJ），跑了→飞快地（ADVERB）                                  |
| 25   | 小狗追小猫             | 追→小狗（SUBJ），追→小猫（OBJ）                                           |
| 26   | 你很聪明               | 很→你（SUBJ），很→聪明（ADJ）                                             |
| 27   | 可爱的小狗追小猫       | 小狗→可爱的（ADJ），追→小狗（SUBJ），追→小猫（OBJ）                      |
| 28   | 你吃红色的苹果         | 吃→你（SUBJ），苹果→红色的（ADJ），吃→苹果（OBJ）                        |
| 29   | 可爱的小狗追可爱的小狗 | 小狗→可爱的（ADJ），追→小狗（SUBJ），小狗→可爱的（ADJ），追→小狗（OBJ） |
| 30   | 他喜欢一个足球         | 喜欢→他（SUBJ），足球→一个（CL），喜欢→足球（OBJ）                       |
| 31   | 你吃一个红色的苹果     | 吃→你（SUBJ），苹果→一个（CL），苹果→红色的（ADJ），吃→苹果（OBJ）      |

#### 连续形容词测试

| 编号 | 输入句子             | 实测依赖                                                                           |
| ---- | -------------------- | ---------------------------------------------------------------------------------- |
| 32   | 你真温柔善良大度     | 真→你（SUBJ），真→温柔（ADJ），真→善良（ADJ），真→大度（ADJ）                  |
| 33   | 他很聪明善良温柔大度 | 很→他（SUBJ），很→聪明（ADJ），很→善良（ADJ），很→温柔（ADJ），很→大度（ADJ） |
| 34   | 你真温柔温柔         | 真→你（SUBJ），真→温柔（ADJ），真→温柔（ADJ）                                   |

### 3.3 边界测试与复测

| 输入                         | 检查内容               | 实测结果                             |
| ---------------------------- | ---------------------- | ------------------------------------ |
| `你 真 温柔 善良 大度！？` | 空格及句末标点         | 与“你真温柔善良大度”的四条依赖一致 |
| 空串                         | 缺少主语               | 句子不完整，停在 start               |
| 我踢                         | 缺少宾语               | 句子不完整，停在 object              |
| 你真                         | 缺少形容词             | 句子不完整，停在 complement          |
| 我吃梨                       | 词表外输入             | 词表未收录「梨」                     |
| 我红温了球                   | 不及物动词后出现宾语   | end 无法接收「球」                   |
| 你真温柔球                   | 连续形容词位置出现名词 | after_complement 无法接收「球」      |

test_parser.py 的 3 个测试方法分别覆盖全部内置句、空格与标点、6 个非法输入，复测结果如下

```text
Ran 3 tests in 1.703s

OK
```

另外我们在 Python 3.12、NumPy 2.5.5、jieba 0.42.1 的独立环境中，将 Brain 的随机种子从 0 到 19 遍历尝试，每次对 34 个句子逐条比较了依赖，共 680 次。该项复测固定词表和句子，只改变随机连接的初始化

## 四、问题&总结

1. 主宾语定语共享脑区时，第二个定语会遇到脑区已占用的问题。按所在位置拆分 S_ADJ 与 O_ADJ 后，两处定语可分别从 SUBJ 和 OBJ 读出
2. 初版在读完“温柔”后直接进入 end，再读“善良”时缺少转移。增加可接受且可继续读取 ADJ 的 after_complement 状态，并为每个后续形容词分配独立脑区，兼容单个和连续形容词
3. 仅检查边数无法发现修饰语挂错位置。完整句有 7 个词、6 条边，即使交换两个定语的支配词，边数仍为 6。逐条比较三元组可以检出这类错误，保留计数还可检出重复依赖的遗漏
4. 当前解析器按固定词表和词性规则工作，未收录词需要补充词条。输出仅记录词面与标签，同词重复出现时可以保留次数，无法单凭三元组区分其在原句中的位置
