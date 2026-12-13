# 05　OpenSearch 给已有标题增加精确匹配，并演练回滚

[← 上一章](../04-solr/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)

**验收目标**　能建立新映射，迁移存量文档，用别名切换查询，并判断回滚会不会漏数据。

**实测**　OpenSearch 3.10.1 官方归档单节点，验证新索引的 2 条数据、别名切换、回滚及切回。实验期间无并发写入

<details>
<summary>本章文件 · 1 份</summary>

- [migrate.py](migrate.py)

</details>

<a id="learn-d0604"></a>

**先读懂这一步**　[OpenSearch](../../learn/opensearch.md)

<details>
<summary>先修回顾与原始资料 · OpenSearch</summary>

**OpenSearch**　OpenSearch 的 `bool` 查询组合多个条件。`must` 要求匹配并参与评分，`filter` 限制范围且不计分，`should` 可表达偏好或按设置要求满足一定项数。

[docs.opensearch.org](https://docs.opensearch.org/latest/query-dsl/compound/bool/)　·　[独立练习](#try-d0604)

</details>

产品要按完整书名搜同名版本。现有的 title 用于全文检索，不能把每个词命中当成书名完全相同。新建 title.raw 子字段保存完整字符串，保留原有的全文检索能力。给旧文档改变索引方式时，要让它们重新经历索引过程。

## 启动与数据边界

使用 [官方 tar 包](https://docs.opensearch.org/latest/install-and-configure/install-opensearch/tar/)，核对摘要后解压。在全新、没有外部网络的独立 Linux 环境，用普通用户从解压目录启动。以下只适用于回环上的临时假数据，本实验禁用了安全插件。实际部署需按官方安全配置使用 TLS、认证及最小权限。避免同时运行上一套搜索服务而发生内部通信端口冲突。

```sh
export OPENSEARCH_JAVA_OPTS="-Xms512m -Xmx512m -XX:ActiveProcessorCount=2"
bin/opensearch -Ediscovery.type=single-node -Enetwork.host=127.0.0.1 \
  -Ehttp.port=9201 -Eplugins.security.disabled=true
```

另一终端执行 `curl http://127.0.0.1:9201/`，在 version 中确认实际产品和版本，再在本章目录执行 `python migrate.py`。脚本为每次实验生成一组新名字。逻辑名不带版本号，两个物理索引各自带 v1、v2。

**[migrate.py](migrate.py)**

```python
import json
import uuid
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:9201"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

alias = "catalog-" + uuid.uuid4().hex[:10]
old, new = alias + "-v1", alias + "-v2"

def create(index, exact):
    title = {"type":"text"}
    if exact:
        title["fields"] = {"raw":{"type":"keyword"}}
    request("PUT", "/" + index, {
        "settings": {"number_of_shards":1, "number_of_replicas":0},
        "mappings": {"properties":{"title":title, "price":{"type":"integer"}}}
    })

def find(index):
    query = {"bool":{"filter":[{"term":{"title.raw":"Blue Sea"}},
                               {"range":{"price":{"lte":2500}}}]}}
    result = request("POST", f"/{index}/_search", {"query":query})
    return [h["_id"] for h in result["hits"]["hits"]]

def switch(source, dest):
    request("POST", "/_aliases", {"actions":[
        {"remove":{"index":source, "alias":alias}},
        {"add":{"index":dest, "alias":alias}}
    ]})

create(old, False)
request("PUT", f"/{old}/_alias/{alias}")
for key, title, price in [("A","Blue Sea",2300),("B","Blue Deep Sea",2500)]:
    request("PUT", f"/{old}/_doc/{key}?refresh=wait_for", {"title":title, "price":price})
assert find(alias) == []
create(new, True)
copied = request("POST", "/_reindex?refresh=true", {
    "source":{"index":old}, "dest":{"index":new, "op_type":"create"}
})
assert copied["created"] == 2 and not copied["failures"]
assert find(new) == ["A"] and find(old) == []
switch(old, new)
assert find(alias) == ["A"]
print(alias, "new", find(alias))
switch(new, old)
assert find(alias) == []
print("rollback", find(alias))
switch(old, new)
assert find(alias) == ["A"] and list(request("GET","/_alias/"+alias)) == [new]
print("final", new, find(alias))
```

## 在三次切换前各停一下

1. **切换前**　v1 有 A、B 两条数据，`title.raw` 尚无映射，精确过滤返回空。先创建 v2 的 settings 与 mapping，再用 `_reindex` 从 v1 复制。源文档需要保留 `_source`。示例使用只创建的写入策略，目标已有相同 ID 时会发现冲突。核对 created 为 2、failures 为空且只有 A 精确命中。仅比文档数无法发现字段类型错误。
2. **切到 v2**　一个 `_aliases` 请求同时提交 remove 与 add，应用仍访问同一别名。精确查询现在返回 A。切换的原子性只覆盖别名动作，先前复制数据的整个过程不在这个事务里。
3. **切回再恢复**　回滚后查询又为空，证明调用方确实经过别名。最后再次切到 v2 并查询别名解析结果。应依次看到 `new ['A']`、`rollback []`、`final …-v2 ['A']`。用 Ctrl+C 停止服务。

## 生产前必须回答的问题

实验里没有同时写入。如果源索引在迁移中继续变化，新索引可能缺少新增、改价和删除。可以安排受控写入窗口，或从可回放的变更日志追平增量。考虑版本、重复、乱序和删除事件，并核对两个索引的业务结果。若切换后已有新写入，直接切回旧版也可能丢失可见更新。写别名同时指向多个目标时，还要清楚指定写索引。

**改写题**　在 `_reindex` 之后、切换之前把 v1 的 A 改价为 2900。原始筛选要求价格不高于 2500，v2 仍会错误地返回 A。补一条把最新 A 回放到 v2 的操作，再确认两个索引中价格一致，精确查询不再命中。不要直接复用原本只创建的策略去覆盖同一 ID。

[建索引](https://docs.opensearch.org/latest/api-reference/index-apis/create-index/) · [重建索引](https://docs.opensearch.org/latest/api-reference/document-apis/reindex/) · [索引别名](https://docs.opensearch.org/latest/im-plugin/index-alias/) · [布尔查询](https://docs.opensearch.org/latest/query-dsl/compound/bool/)

## 分项练习

先合上示例，完成下列改写或推演，再展开核对。每次保留一份能证明结果的记录，例如测试输出、前后对照或时序图。

<a id="try-d0604"></a>

### OpenSearch

在 OpenSearch 把标题从单一 text 迁为带 raw 子字段的映射。让调用者继续用同一个别名查询。

<details>
<summary>核对做法与结果</summary>

新建 v2，重建索引，核对数量与异常，再在一组 alias 操作中切换。title.raw 精确查询命中 A，回滚旧索引时这一查询又为空。若迁移期间有写入，得先补齐增量再切换。

[回看讲解](#learn-d0604)

</details>

---

[← 上一章](../04-solr/README.md)　·　[从零学](../../learn/README.md)　·　[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-05)
