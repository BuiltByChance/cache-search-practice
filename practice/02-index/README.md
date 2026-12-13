# 02　从三条标题手算一次倒排索引

[← 上一章](../01-cache/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-elastic/README.md)

**验收目标**　能预测同一组数据在精确字段、全文 AND 与短语查询下的结果。

**实测**　Python 3 标准库，逐词记录位置，检查交集与正反短语

<details>
<summary>本章文件 · 1 份</summary>

- [inverted.py](inverted.py)

</details>

<a id="learn-d0601"></a>

**先读懂这一步**　[搜索引擎](../../learn/search-engine.md)

<details>
<summary>先修回顾与原始资料 · 搜索引擎</summary>

**搜索引擎（Search Engine）**　全文检索通常先用分析器切分并规范化文本，再建立从词项到文档的倒排索引。查询时用适配的分析器得到词项，查找候选文档并计算相关性。

[docs.opensearch.org](https://docs.opensearch.org/latest/analyzers/)　·　[elastic.co](https://www.elastic.co/docs/solutions/search/full-text/how-full-text-works)　·　[独立练习](#try-d0601)

</details>

先不装服务。用纸写下三本书 A「Blue Sea」、B「Blue Deep Sea」、C「Red Sea」。如果每次搜索都把书全部扫一遍，书越多要看的标题越多。倒过来组织一次，把词放在左边，右边放包含它的文档和位置。这里位置从 0 起。

| 词 | 文档与位置 |
| --- | --- |
| blue | A 0，B 0 |
| sea | A 1，B 2，C 1 |
| deep | B 1 |
| red | C 0 |

## 先预测再运行

1. 输入 `blue sea` 只要两词都在，就取两个文档集合的交集。A、B 都在。
2. 要求相邻且顺序相同，再检查 sea 的位置是否正好比 blue 大 1。只剩 A。倒过来搜 `sea blue` 一个都不匹配。
3. 按 SKU 过滤时要保留完整编码。例如 `BK-17` 不应按标题规则拆出 bk 和 17。把标识放在精确字段，把自然语言放在全文字段。按价格做范围判断则要用数值字段。

执行 `python inverted.py`，应看到 `AND ['A', 'B'] phrase ['A']`。

**[inverted.py](inverted.py)**

```python
import re
from collections import defaultdict

def tokens(s):
    return re.findall("[a-z0-9]+", s.lower())  # 仅面向本题的英文样本

docs = {"A": "Blue Sea", "B": "Blue Deep Sea", "C": "Red Sea"}
postings = defaultdict(lambda: defaultdict(list))
for doc, title in docs.items():
    for pos, word in enumerate(tokens(title)):
        postings[word][doc].append(pos)

def phrase(a, b):
    same = postings[a].keys() & postings[b].keys()
    return sorted(d for d in same
                  if any(pos + 1 in postings[b][d] for pos in postings[a][d]))

both = sorted(postings["blue"].keys() & postings["sea"].keys())
together = phrase("blue", "sea")
print("sea", dict(postings["sea"]), "AND", both, "phrase", together)
assert both == ["A", "B"] and together == ["A"]
assert phrase("sea", "blue") == []
```

## 从手算走到真实索引

这段代码故意只处理英文和数字。对中文运行 `tokens("蓝色海洋")` 会得到空列表。实际产品先用分析接口检查字符过滤、分词与词项归一化，建立固定的中英文测试集，再选语言分析器。停用词可能留下位置间隔，同义词还可能引入同一位置的多个词。比较真实产品时，不能从这里的正则推断它们的处理结果。

匹配集合和排序是两个问题。先通过精确过滤缩小范围，再看命中词频、词在语料中的常见程度和字段长度如何影响评分。小语料里同分很常见。需要稳定翻页时先规定唯一的次级排序键，变化频繁的索引还需考虑读取快照。[Lucene 的索引概念](https://lucene.apache.org/core/10_3_1/core/org/apache/lucene/index/package-summary.html) · [Elastic 文本分析](https://www.elastic.co/docs/manage-data/data-store/text-analysis)

## 自己补一个更新操作

把 B 改成 `Blue Sea`，再删掉 C。先写出倒排表，再改代码。若重建全表，sea 应只含 A、B，两者的位置都为 1。若做增量更新，必须先消掉 B 原来的 deep 和旧位置，C 的 red 与 sea 也不能残留。给它们分别加断言，再去下一章观察真实搜索引擎如何让修改可见。

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-d0601"></a>

### 搜索引擎（Search Engine）

用两篇分别包含 blue sea 和 sea blue 的文档手工建立词项到文档与位置的索引。

<details>
<summary>核对做法与结果</summary>

两个词的 posting 求交可命中两篇。短语还要求第二个词的位置是第一个词位置加一。更新标题时要移除旧词项与位置，否则还会误命中。

[回看讲解](#learn-d0601)

</details>

---

[← 上一章](../01-cache/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-02)　·　[下一章 →](../03-elastic/README.md)
