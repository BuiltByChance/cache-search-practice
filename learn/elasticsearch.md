# Elasticsearch 搜标题、查编号、卡价格上限，三件事为什么用三种写法

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/03-elastic/README.md)　·　[独立练习](../practice/03-elastic/README.md#try-d0602)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[搜索引擎](search-engine.md)

商品 A 是 Blue Sea，2300 分。B 是 Blue Deep Sea，2500 分。C 是 Red Sea，2700 分。需求是「标题里同时有 blue 和 sea，价格低于 2500」。有人写出 `Blue` 却搜不到 A，另一人写了两个词却搜出 C。先从怎样存数据开始查。

## 先认识一个请求经过的三层

Elasticsearch 保存一份份 JSON 文档。属于同一套检索规则的文档放入一个**索引**。每份文档有编号和正文。**映射**指明正文里每个字段应该按什么方式索引。HTTP 是访问程序和搜索服务之间传送请求的方式。查询 DSL 是这个服务用 JSON 对象表达检索条件的语言。

配套 03-elastic 使用一个本机单节点和三份假数据。按该章步骤准备 Linux 环境和官方发行包。仅在隔离环境使用配套的本地参数。启动后，在第二个终端用 `curl http://127.0.0.1:9200/` 检查版本，再进入 03-elastic 运行 `python search.py`。脚本只用 Python 标准库，每次新建一个不同名字的练习索引。

下面的代码从这个文件拆开讲。先在编辑器复制一份为 `walk.py`，要加打印就在副本中加。不要把只有一个变量的片段单独当完整程序。

## 第一步，读懂 request 是怎样发送数据的

找到 `def request(method, path, body=None):`。method 是操作方式，path 是地址末尾的路径，body 是随请求携带的数据。脚本把地址分成 `base` 和 `path`。比如索引名若叫 books-demo，`"/" + index` 会拼成 /books-demo。

- `json.dumps(body).encode()` 先把 Python 字典变成 JSON 文字，再变成网络传输的字节。body 是 None 时保持没有正文。
- `Request(...)` 填好地址、HTTP 方法和内容类型。`urlopen` 发送，`json.load(res)` 将 JSON 回复转回 Python 对象。以 `with` 进入的响应在用完后关闭。
- `PUT` 在指定地址创建索引或写一份文档。`POST` 用于提交查询等请求。`DELETE` 在本练习最后删除这次索引中的 B。出现 HTTP 错误时看请求路径、状态码与服务返回的错误内容。

## 第二步，给三个字段分配三种读法

```python
fields = {"title": {"type": "text", "analyzer": "standard"},
          "sku": {"type": "keyword"}, "price": {"type": "integer"}}
```

最外层的花括号是字段名字到配置的字典，里层花括号说明这一列的属性。title 用 text，standard 分析器把这组英文标题拆成小写词项。sku 是完整编号，按 keyword 精确查。price 是整数，才能按数值比较。建索引时将 fields 放入 `mappings.properties`。`dynamic: strict` 让未定义字段直接报错，避免拼错键名却无人发现。

在文件中找 `_analyze` 请求，它把 Blue Sea 送给 title 字段的分析器。程序打印 `[('blue', 0), ('sea', 1)]`，每个小括号里是一个词和它的位置。文档写入后，原始正文仍为 Blue Sea，索引中用于检索的词已经是 blue 和 sea。

## 第三步，读懂三个有层次的条件

```python
both = {"match": {"title": {"query":"BLUE Sea", "operator":"and"}}}
phrase = {"match_phrase": {"title":"blue sea"}}
cheap = {"bool": {"must":[both], "filter":[{"range":{"price":{"lt":2500}}}]}}
```

**both**　先看操作名 match，再看字段 title。query 是用户输入，operator 设为 and 要求分析后两个词都出现，A、B 符合。不写 and 时默认 or，此例含 sea 的 C 也可能加入。

**phrase**　match_phrase 需要核对词的位置，本例默认相邻且同序。B 在中间多了 Deep，所以只留下 A。

**cheap**　bool 将多个条件装起来。`[both]` 是只含一个条件的列表，both 已经是定义好的 Python 字典。must 中命中的文本条件可参与相关性评分。filter 只负责判断能否保留。range 对 price 做范围判断，lt 是小于，2500 本身不算。最终只有 A。

## 第四步，沿着响应找到书号

```python
def ids(q):
    obj = request("POST", f"/{index}/_search", {"query": q, "_source": False})
    return sorted(h["_id"] for h in obj["hits"]["hits"])
```

`f"...{index}..."` 将本轮索引名填进路径。`"_source": False` 说本次不用把原文一起发回。响应中第一层 hits 是一组结果信息，里面同名的 hits 才是当前页文档列表。`for h in ...` 逐个取结果，`h["_id"]` 读文档编号。为了方便断言，返回时按编号排序。这会丢掉搜索返回的相关性顺序，适合本例核对集合。

在 walk.py 里找到 `obj = request` 的下一行，保持和 return 相同的缩进加 `print(obj)`，运行 `python walk.py`，亲自找两层 hits。先保留脚本末尾更新与删除之前的输出。

| 输入 | 初次结果 | 解释 |
| --- | --- | --- |
| `ids(both)` | A、B | 两个词都有 |
| `ids(phrase)` | A | 两个词相邻 |
| `ids(cheap)` | A | B 恰好等于上限 |
| `ids({"term":{"title":"Blue"}})` | 空 | term 直接找词项，索引里是小写 blue |
| `ids({"term":{"sku":"A"}})` | A | SKU 用完整编号索引 |

## 改完价格什么时候搜得到

脚本把 A 改成 2700，删除 B。再次查 both 只剩 A，查 cheap 为空。写入完成与新内容可供搜索之间可能有间隔，配套使用 `refresh=wait_for` 等待刷新。文档按相同地址完整 PUT 时要发送希望保留的全部字段。实验结束后按配套说明停止实例。

<details>
<summary>改写题　预算改成不高于 2500，结果要包含 B。怎样证明改对了？</summary>

复制定义 cheap 的那一行，变量名改为 budget，把 lt 改成 lte。在末尾改价和删除前加入 `print(ids(budget))`。你应看到 A、B。再把查询换成 phrase，价格不变却只剩 A。这样能分清文本条件失败与价格条件失败。

</details>

[match](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-match-query)　·　[精确词项](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-term-query)　·　[组合条件](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-bool-query)

## 换个情况，自己判断

标题必须同时包含 blue 和 sea，价格必须严格低于 2500 分。A 为 Blue Sea 2300，B 为 Blue Deep Sea 2500，C 为 Red Sea 2100。谁符合？

- **A**　只有 A
- **B**　A 与 C
- **C**　A 与 B

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** A 两个词都有，价格也低于上限。标题要求全部词都匹配，价格范围要用严格小于。

**如果你选了 B**　C 符合价格条件，但只有 sea。若使用满足任意一个词的规则就容易多搜出它。

**如果你选了 C**　B 的价格恰好等于 2500。把 lt 写成 lte 才会多收这一项。

</details>

---

**继续动手**　[Elasticsearch 把搜索框和筛选条件拆开](../practice/03-elastic/README.md)　·　[独立完成一道变式](../practice/03-elastic/README.md#try-d0602)

**原始资料**　[elastic.co](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-term-query)

[← 搜索引擎](search-engine.md)　·　[专题目录](README.md)　·　[Apache Solr →](solr.md)
