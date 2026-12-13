# 04　Solr 给搜索结果增加书架分类数

[← 上一章](../03-elastic/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-opensearch/README.md)

**验收目标**　能建 core，定义 schema，分开写文本条件、过滤范围、返回字段、排序和分类统计。

**实测**　Apache Solr 10.1.0 slim、Java 21，单机 core。创建字段，验证过滤后的 facet、覆盖写入和删除

<details>
<summary>本章文件 · 1 份</summary>

- [facet.py](facet.py)

</details>

<a id="learn-d0603"></a>

**先读懂这一步**　[Apache Solr](../../learn/solr.md)

<details>
<summary>先修回顾与原始资料 · Apache Solr</summary>

**Apache Solr**　Solr 的分面检索（Faceting）在查询匹配的文档范围内，按字段值等条件分类并统计各组数量，常用于结果页的筛选栏。

[solr.apache.org](https://solr.apache.org/guide/solr/latest/query-guide/faceting.html)　·　[独立练习](#try-d0603)

</details>

商品列表左边的「旅行 1，自然 1」究竟统计哪些书？本章让筛选条件同时决定列表与分类数字。

## 先建空的 core

下载 [Solr 10.1 二进制包](https://solr.apache.org/downloads.html)，核对摘要并解压。准备 Java 21 和普通用户权限。使用隔离本机环境的全新目录，确保 8983 空闲。以下在发行包根目录执行。只用单机模式，忽略集群管理和副本选主。

```sh
java -version
bin/solr start -f --user-managed --host 127.0.0.1 -p 8983 -m 384m
```

在另一个终端、同一发行包根目录建一个空 core。使用默认配置集，随后显式加业务字段。已有同名 core 时换一个全新练习目录和端口，并同步修改代码中的地址，避免改变旧数据。

```sh
bin/solr create -c booklab --solr-url http://127.0.0.1:8983
curl 'http://127.0.0.1:8983/solr/booklab/schema/uniquekey'
```

确认唯一键为 id，切回本章目录，执行 `python facet.py`。脚本假设这些字段尚未创建。重复执行时保留创建好的 schema，跳过初始的 add-field 循环即可。默认配置允许自动加字段，实际项目应明确控制 schema 演进，避免拼错字段名仍把数据写进去。

**[facet.py](facet.py)**

```python
import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:8983/solr/booklab"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

for name, kind in [("label_book","text_general"),("shelf_book","string"),("cents_book","pint")]:
    request("POST", "/schema", {"add-field":{
        "name":name, "type":kind, "stored":True, "indexed":True, "multiValued":False
    }})

def item(key, title, area, price):
    return dict(id=key, label_book=title, shelf_book=area, cents_book=price)

def page():
    params = urlencode({"q":"label_book:sea", "fq":"cents_book:[* TO 2500]",
                        "fl":"id,cents_book", "sort":"cents_book asc,id asc",
                        "facet":"true","facet.field":"shelf_book","facet.mincount":"1",
                        "wt":"json","json.nl":"map"})
    result = request("GET", "/select?" + params)
    ids = [r["id"] for r in result["response"]["docs"]]
    buckets = result["facet_counts"]["facet_fields"]["shelf_book"]
    print(ids, buckets)
    return ids, buckets

request("POST", "/update?commit=true", [
    item("A","Blue Sea","travel",2300), item("B","Blue Deep Sea","nature",2500),
    item("C","Red Sea","travel",2700)])
assert page() == (["A","B"], {"travel":1, "nature":1})
request("POST", "/update?commit=true", [item("A","Blue Sea","travel",2800)])
assert page() == (["B"], {"nature":1})
request("POST", "/update?commit=true", {"delete":{"id":"B"}})
assert page() == ([], {})
```

## 拆开一次请求

- `label_book` 用 text_general 分析英文，`shelf_book` 使用不分词的 string，同一个书架名只对应一个桶。`cents_book` 是整数。字段按约定是单值。默认配置中原有的 id 负责标识文档。
- `q=label_book:sea` 决定主要匹配。`fq=cents_book:[* TO 2500]` 进一步过滤且包含 2500。Solr 语法中的方括号是闭区间，花括号表示开区间。
- `fl` 只要求返回 id 和价格。`sort` 加 id 为同价项目定序。`facet.field` 指定分类字段，`facet.mincount=1` 隐去计数为零的分类。分类统计针对匹配集合，页面行数只限制返回的文档。
- `commit=true` 让本次实验按写入顺序检查可见结果。生产批量导入需根据可见性和持久化目标安排 soft commit、hard commit 等策略，避免每条文档提交一次。

第一次能看到 A、B，travel 与 nature 各 1。C 的 2700 超出范围。第二次仍用 id A 写入一份完整文档，价格变成 2800，结果只剩 B。最后按 id 删除 B，列表和桶都空。观察桶时只比较键与数值，不依赖 JSON 属性顺序。

**排错**　报找不到类型时先 GET `/schema/fieldtypes` 核对配置集。看不到分类键时检查 `facet=true`、字段拼写和返回结构，示例明确要求 `json.nl=map`。连接成功却 404 时确认 core 名称及 `/solr/booklab` 路径。完成后 Ctrl+C 停服务。

## 改写验收

在第一次 page 调用时加 `rows=1`。应只返回 A，但两个分类各 1。再去掉价格过滤条件，并把 rows 改成 0。列表为空，travel 为 2，nature 为 1。这是只取统计数据的一次查询。

[控制脚本](https://solr.apache.org/guide/solr/latest/deployment-guide/solr-control-script-reference.html) · [Schema API](https://solr.apache.org/guide/solr/latest/indexing-guide/schema-api.html) · [查询参数](https://solr.apache.org/guide/solr/latest/query-guide/common-query-parameters.html) · [Faceting](https://solr.apache.org/guide/solr/latest/query-guide/faceting.html) · [写入处理器](https://solr.apache.org/guide/solr/latest/indexing-guide/indexing-with-update-handlers.html)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-d0603"></a>

### Apache Solr

Solr 的 sea 查询只看不超过 2500 分的商品，要求返回货架分类数。将 A 调价到 2800 后重查。

<details>
<summary>核对做法与结果</summary>

用 q 选文本，fq 限价，fl 控制返回字段，facet.field 取货架。初始 A、B 两条，travel 与 nature 各 1，调价后只剩 B 与 nature 1。缩小 rows 不应误改匹配集合总数。

[回看讲解](#learn-d0603)

</details>

---

[← 上一章](../03-elastic/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-04)　·　[下一章 →](../05-opensearch/README.md)
