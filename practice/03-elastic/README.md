# 03　Elasticsearch 把搜索框和筛选条件拆开

[← 上一章](../02-index/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-solr/README.md)

**验收目标**　能为三个字段选类型，写出查询 DSL，用分析接口和命中 ID 解释看似矛盾的搜索结果。

**实测**　Elasticsearch 9.5.7 Linux 单节点。实际验证分词、全文 AND、短语、精确 SKU、改价及删除后的结果

<details>
<summary>本章文件 · 1 份</summary>

- [search.py](search.py)

</details>

<a id="learn-d0602"></a>

**先读懂这一步**　[Elasticsearch](../../learn/elasticsearch.md)

<details>
<summary>先修回顾与原始资料 · Elasticsearch</summary>

**Elasticsearch**　Elasticsearch 的 `match` 会分析输入文本再查询，`term` 面向已经写入索引的精确词项。字段映射决定了原始内容会怎样进入索引。

[elastic.co](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-term-query)　·　[独立练习](#try-d0602)

</details>

## 准备本地实验

获取 [Linux 官方归档并核验摘要](https://www.elastic.co/guide/en/elasticsearch/reference/current/targz.html)。解压后，用普通用户在发行包目录运行以下命令。使用全新目录和隔离网络，只含本机假数据。为便于直接观察 HTTP，练习临时关闭安全功能并只监听回环地址。真实部署应保留认证、授权及 TLS，不能对已有集群复用这组参数。

```sh
export ES_JAVA_OPTS="-Xms512m -Xmx512m -XX:ActiveProcessorCount=2"
bin/elasticsearch -Ediscovery.type=single-node -Enetwork.host=127.0.0.1 \
  -Ehttp.port=9200 -Expack.security.enabled=false \
  -Expack.security.autoconfiguration.enabled=false -Expack.ml.enabled=false
```

另一终端执行 `curl http://127.0.0.1:9200/`，看到 version.number 后，回到本章源码目录执行 `python search.py`。只用标准库。每次运行自动创建不同名称的索引，脚本只处理本次写入的文档。

## 写入前决定映射

| 字段 | 类型 | 决定类型的问题 |
| --- | --- | --- |
| title | text + standard | 要把一句话拆成词，支持全文、短语 |
| sku | keyword | 要按完整编码原样匹配 |
| price | integer | 要按整数分做范围比较 |

练习使用一个主分片和零副本，适用于单节点演示，无冗余。`dynamic: strict` 让拼错字段直接报错。文档 ID 取 SKU，重复 PUT 同一个 ID 的整份资料会替换它，漏发的字段不会自动合并。只改部分字段需区分 Update API。

**[search.py](search.py)**

```python
import json
import uuid
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:9200"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

index = "books-" + uuid.uuid4().hex[:10]
fields = {"title": {"type": "text", "analyzer": "standard"},
          "sku": {"type": "keyword"}, "price": {"type": "integer"}}
request("PUT", "/" + index, {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {"dynamic": "strict", "properties": fields}
})

def ids(q):
    obj = request("POST", f"/{index}/_search", {"query": q, "_source": False})
    return sorted(h["_id"] for h in obj["hits"]["hits"])

def save(sku, title, price):
    request("PUT", f"/{index}/_doc/{sku}?refresh=wait_for",
            {"sku": sku, "title": title, "price": price})

analysis = request("POST", f"/{index}/_analyze", {"field":"title", "text":"Blue Sea"})
print(index, [(t["token"], t["position"]) for t in analysis["tokens"]])
save("A", "Blue Sea", 2300)
save("B", "Blue Deep Sea", 2500)
save("C", "Red Sea", 2700)

both = {"match": {"title": {"query":"BLUE Sea", "operator":"and"}}}
phrase = {"match_phrase": {"title":"blue sea"}}
cheap = {"bool": {"must":[both], "filter":[{"range":{"price":{"lt":2500}}}]}}
assert ids(both) == ["A","B"] and ids(phrase) == ["A"] and ids(cheap) == ["A"]
assert ids({"term":{"title":"Blue"}}) == []
assert ids({"term":{"sku":"A"}}) == ["A"]
print("AND", ids(both), "phrase", ids(phrase), "cheap", ids(cheap))

save("A", "Blue Sea", 2700)
request("DELETE", f"/{index}/_doc/B?refresh=wait_for")
print("after price and deletion", ids(both), ids(cheap))
assert ids(cheap) == [] and ids(both) == ["A"]
```

## 用四个问题读输出

1. **为什么 `Blue` 搜不到**　`_analyze` 显示标题产生 `blue 0` 和 `sea 1`。`term` 查已索引的确切词项，按当前映射直接拿大写 Blue 比较会落空。`match` 在查询时也运行分析流程。不要靠给字段随便加后缀修复，先检查 mapping 和分析结果。
2. **为什么多出 B**　`operator: and` 要求两个词都出现，不关心中间是否有 Deep。`match_phrase` 在这里要求相邻且顺序相符，故 A、B 变为 A。若用普通 match 而不写 operator，默认 OR 还会命中 C。
3. **2500 为什么不算便宜**　价格放在 `filter`，不参与相关性打分。`lt` 不含边界，只有 A 能过。改成 `lte` 应加上 B。固定 SKU 也适合放在 filter。
4. **为什么写成功有时还搜不到**　写入响应与搜索可见性有时间差。程序用 `refresh=wait_for` 等待下一次刷新，让测试可重复。不要为每个线上写入强制刷新。这里三条记录小于默认页大小，不能把当前页条数当作整个索引的文档数。

程序先输出 `AND ['A', 'B'] phrase ['A'] cheap ['A']`，再把 A 提价到 2700 并删除 B。此时 AND 仍命中 A，便宜集合变成空。退出后 Ctrl+C 停服务。

## 不看代码重写一遍

只显示含 sea 且价格不高于 2500 的书，要求从低到高排序，同价按 sku。把输入限定为最初三本书。应先 A 后 B。将 `_source` 改为仅投影 title 与 price，核对响应中是否还包含 `_id`。若排序报 text 类型错误，检查排序用的是 sku 还是 title。

[Match](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-match-query) · [Term](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-term-query) · [Analyze](https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-indices-analyze) · [刷新参数](https://www.elastic.co/docs/reference/elasticsearch/rest-apis/refresh-parameter)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-d0602"></a>

### Elasticsearch

给 Elasticsearch 同时做库存编号精确检索、标题全文 AND、相邻短语和价格过滤。

<details>
<summary>核对做法与结果</summary>

编号用 keyword 与 term，标题用 text 与 match 或 match_phrase，数值范围放在 filter。用 _analyze 确认词项与位置。本例 AND 命中 A、B，短语只有 A。比较 lt 和 lte 的边界。

[回看讲解](#learn-d0602)

</details>

---

[← 上一章](../02-index/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-03)　·　[下一章 →](../04-solr/README.md)
