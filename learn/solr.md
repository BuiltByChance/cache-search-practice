# Apache Solr 列表只显示一本，为什么旁边两个分类各有一本

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/04-solr/README.md)　·　[独立练习](../practice/04-solr/README.md#try-d0603)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[搜索引擎](search-engine.md)

搜索页左边显示「旅行 1、自然 1」，右边本页只显示一本书。是分类数字统计错了吗？用 Solr 做一次分页与分类计数，你会发现决定**哪些书符合要求**和决定**本页带回几本**是两次不同的选择。

## 先学会读一次 Solr 请求

Solr 是基于 Lucene 的搜索服务。这次用单机方式，一个 core 是一套可独立查询的索引及其相关配置。取名 booklab。schema 描述字段如何索引、存储和解释。facet 是对匹配集合按某个字段分组计数，结果里的每个分类及其数量常叫一个桶。

按配套 04-solr 的顺序准备 Java 21、Solr 10.1 和单独的本机实验目录。在一个终端启动，在另一个终端创建 booklab。`-p 8983` 指使用的端口，`-f` 保持前台运行。执行 `curl 'http://127.0.0.1:8983/solr/booklab/schema/uniquekey'` 应看到本实验使用的唯一标识字段 id。若 404，先检查 core 名和地址路径。

## 把程序先停在第一次查询之后

复制配套 facet.py 到同目录，命名为 `books.py`。打开副本，保留到第一句 `assert page() == ...` 为止，去掉后续改价与删除部分。用 `python books.py` 运行。第一次会在空 core 中注册三个字段，再写入三份文档。已建好字段时别重复跑 add-field 循环，后续可以只保留文件开头的导入、base、request、item、page 函数，加需要执行的查询。

| id | label_book 标题 | shelf_book 分类 | cents_book 价格 |
| --- | --- | --- | ---: |
| A | Blue Sea | travel | 2300 |
| B | Blue Deep Sea | nature | 2500 |
| C | Red Sea | travel | 2700 |

`for name, kind in [...]` 从列表里每次拿一对「字段名、类型」。text_general 会分析文本，string 将分类名整体保存为检索词项，pint 表示整数。`stored=True` 是可以取回原值，`indexed=True` 是可以按字段搜索，`multiValued=False` 表示这里每个字段只放一个值。

## 打开 page 函数逐项读

```python
params = urlencode({"q":"label_book:sea", "fq":"cents_book:[* TO 2500]",
                    "fl":"id,cents_book", "sort":"cents_book asc,id asc",
                    "facet":"true","facet.field":"shelf_book","facet.mincount":"1",
                    "wt":"json","json.nl":"map"})
```

这是文件中的一段。`urlencode` 将 Python 字典变成能放在 URL 问号之后的一串参数，处理空格、冒号和方括号。可以在下一行同样缩进加 `print(params)` 观察编码。

1. q 是主查询，冒号左边选字段，右边写要查的内容。标题含 sea 的 A、B、C 都匹配。
2. fq 是再加的过滤。`[* TO 2500]` 中星号表示不指定下界，方括号包含 2500。现在是 A 和 B。
3. fl 指定带回 id、cents_book 两列。sort 先按以分为单位的价格升序，同价再按 id，结果 A 在前。
4. facet 打开分类计算。`facet.field` 按书架名归类，`facet.mincount` 为 1 表示不显示计数为零的桶。wt 选 JSON 响应，`json.nl=map` 让命名列表在本例中以对象形式返回。

接下来的 `result = request("GET", "/select?" + params)` 把请求发给 booklab 的查询入口。`result["response"]["docs"]` 取得当前页文档数组。列表推导式 `[r["id"] for r in ...]` 从每本书中取出编号。分类数字放在另一路径 `result["facet_counts"]["facet_fields"]["shelf_book"]`。一个响应同时给出了两份结果。

## 自己把页面缩成一行

在 page 的参数字典中加 `"rows":"1",`。只请求一条返回记录，匹配集合仍有 A、B 两条。现在要将原来的断言改成 `assert page() == (["A"], {"travel":1, "nature":1})`。确保重复运行前已经跳过建字段的循环。再试把 rows 改为 0，列表为空，分类仍存在。

回到配套完整过程。用同一个 id 将 A 的价格改成 2800 后，含 sea 且价格合格的只有 B，自然类变为 1。再按编号删除 B，列表和分类都为空。示例用 `commit=true` 等待提交后再检查，批量写入时需要结合可见性与持久性要求制定提交策略。

<details>
<summary>改写练习　恢复最初三份文档，只统计所有标题含 sea 的分类数量，不返回书本列表。</summary>

保留 q 和分类参数，去掉整个 fq 参数，设 rows 为 0。预期 docs 为空，分类 travel 为 2、nature 为 1。若 travel 仍为 1，检查是否还带着价格过滤，或跑了删除步骤后没重新写入完整数据。比较桶名和数量即可，JSON 对象的键顺序不影响结果。

</details>

[Solr 入门与 core](https://solr.apache.org/guide/solr/latest/getting-started/solr-tutorial.html)　·　[常用查询参数](https://solr.apache.org/guide/solr/latest/query-guide/common-query-parameters.html)　·　[分类统计](https://solr.apache.org/guide/solr/latest/query-guide/faceting.html)

## 换个情况，自己判断

Solr 查询共命中 12 本书，其中旅行类 7 本。只将 rows 从 10 改为 2，分类统计仍以全部命中为范围。旅行类计数是多少？

- **A**　2
- **B**　7
- **C**　12

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** rows 限制返回的结果文档条数。分类统计使用的匹配集合没有被这个分页参数缩小。

**如果你选了 A**　2 是当页最多展示几本。当前页可能还包括其他分类。

**如果你选了 C**　12 是所有类别合计命中的文档数，旅行类只有其中一部分。

</details>

---

**继续动手**　[Solr 给搜索结果增加书架分类数](../practice/04-solr/README.md)　·　[独立完成一道变式](../practice/04-solr/README.md#try-d0603)

**原始资料**　[solr.apache.org](https://solr.apache.org/guide/solr/latest/query-guide/faceting.html)

[← Elasticsearch](elasticsearch.md)　·　[专题目录](README.md)　·　[OpenSearch →](opensearch.md)
