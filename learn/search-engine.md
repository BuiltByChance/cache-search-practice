# 搜索引擎怎样从三个书名里找出一句完整短语

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/02-index/README.md)　·　[独立练习](../practice/02-index/README.md#try-d0601)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

页面有三本书。A 叫 Blue Sea，B 叫 Blue Deep Sea，C 叫 Red Sea。读者输入 blue sea。想找到包含这两个词的书时，A、B 都符合。想找到连续出现这两个词的书时，应该只返回 A。如何让程序理解这两种要求？

## 从顺着书查词，到顺着词查书

如果每次查询都拿出全部书名重新检查，书越多，重复工作越多。可以在保存时先整理一份从词指向书的目录，称为**倒排索引**。以下先按空格拆开英文书名，统一小写，并且保存每个词在书名里的位置。第一个位置从 0 开始。

| 词项 | A | B | C |
| --- | --- | --- | --- |
| blue | 0 | 0 | 无 |
| deep | 无 | 1 | 无 |
| sea | 1 | 2 | 1 |
| red | 无 | 无 | 0 |

「含有两个词」只要找 blue 那一行和 sea 那一行都出现的书号。「恰好连着」还要判断，在某本书里 sea 的位置是否正好是 blue 的位置加一。

## 自己建一份能打印的索引

在空白文件夹新建 `index_demo.py`，用 `python index_demo.py` 执行。

```python
books = {"A": "Blue Sea", "B": "Blue Deep Sea", "C": "Red Sea"}
index = {}
for book, title in books.items():
    words = title.lower().split()
    for position, word in enumerate(words):
        if word not in index:
            index[word] = {}
        if book not in index[word]:
            index[word][book] = []
        index[word][book].append(position)

print(index["blue"])
print(index["sea"])
both = set(index["blue"]) & set(index["sea"])
print(sorted(both))
```

`title.lower()` 把英文大写字母转小写，`split()` 按空白切成列表。`enumerate(words)` 每次交出「第几个」与「这个词」。外层循环换书，内层循环逐词处理当前书。

第一次碰到 blue，要先建词到书号的字典，再建 A 的位置列表，最后把 0 放进去。第二本书也有 blue，只需在已有的 blue 下面增加 B。于是 `index["blue"]` 是 `{'A':[0], 'B':[0]}`。保留位置列表的原因是同一本书中同一个词可能出现两次。

`set(字典)` 提取不重复的键。集合之间的 `&` 表示交集，保留两边都有的元素。`sorted` 排好书号再显示，得到 `['A', 'B']`，方便复查。

## 加一个「必须相邻」条件

将这段接在文件末尾。

```python
matches = []
for book in sorted(both):
    for position in index["blue"][book]:
        if position + 1 in index["sea"][book]:
            matches.append(book)
            break
print(matches)
```

A 的 blue 在 0，0 加 1 在 sea 列表 [1] 里，因此加入 A。`break` 只跳出最内层的位置循环，防止同一本书加入两次，又能继续检查下一本。B 的 blue 也在 0，但它的 sea 在 2，所以 B 没有通过。结果只有 A。

配套 02-index 的 inverted.py 使用 `re.findall("[a-z0-9]+", s.lower())`。方括号规定允许的小写英文字母和数字，加号表示连续一个或多个。这个例子能处理英文标点，中文输入需要选择合适的分析器。`defaultdict(list)` 在首次按不存在的键取值时创建空列表，减少了前面手写的两个 if。

## 真正的搜索引擎还做什么

建索引的过程中，把文本变成适合检索的词项及位置，这一过程叫分析。查询输入也要按合适规则处理。找到候选后，系统还能根据词有多常见、出现次数与字段长度等估计相关性，并应用价格或权限过滤。这里的 sorted 只是按字母输出，没算相关性分值。

<details>
<summary>试着加 D，标题是 Blue Blue Sea。它应命中短语吗？如果只看 blue 第一次出现的位置呢？</summary>

D 的 blue 位置是 [0, 1]，sea 位置是 [2]。0 的下一个位置 1 不合，1 的下一个位置 2 符合。完整代码会返回 A、D，只保留第一个位置会漏掉 D。再把第一个代码块中 `&` 改成 `|`，那是并集，表示出现任一词。此时若沿用第二段，要先处理某个词在候选书里缺失的情况。

</details>

[全文检索怎样工作](https://www.elastic.co/docs/solutions/search/full-text/how-full-text-works)　·　[分析器的组成](https://docs.opensearch.org/latest/analyzers/)

## 换个情况，自己判断

按空格分词并统一小写。书名有 Blue Sea、Blue Deep Sea 和 Sea Blue。要求 blue 后面紧接 sea，哪些命中？

- **A**　三本都命中
- **B**　只有 Blue Sea
- **C**　Blue Sea 与 Blue Deep Sea

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 短语要求词和位置都符合。第一本两个词的先后顺序和距离同时满足。

**如果你选了 A**　三本都包含这两个词，但有的顺序相反，有的中间隔了别的词。

**如果你选了 C**　后一本中间隔着 deep。如果允许中间插词，才可能让它也命中。

</details>

---

**继续动手**　[从三条标题手算一次倒排索引](../practice/02-index/README.md)　·　[独立完成一道变式](../practice/02-index/README.md#try-d0601)

**原始资料**　[docs.opensearch.org](https://docs.opensearch.org/latest/analyzers/)　·　[elastic.co](https://www.elastic.co/docs/solutions/search/full-text/how-full-text-works)

[← Memcached](memcached.md)　·　[专题目录](README.md)　·　[Elasticsearch →](elasticsearch.md)
