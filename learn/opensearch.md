# OpenSearch 给旧书库增加书名精确查找，切换后还可以切回来

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/05-opensearch/README.md)　·　[独立练习](../practice/05-opensearch/README.md#try-d0604)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[从本机地址到 HTTP 请求与 JSON 响应](basics/network.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[进程、日志、端口、磁盘与容器](basics/ops.md)

**需要时回看**　[搜索引擎](search-engine.md)　·　[Elasticsearch](elasticsearch.md)

书库里有 A《Blue Sea》和 B《Blue Deep Sea》。原来只需按词搜索，现在用户勾选「书名完全相同」，要求只命中完整的 Blue Sea。不能把所有查询直接换成精确查找，原来的按词搜索也要继续工作。下面让同一份标题按照两种方式建立索引。

## 先画出三个名字

OpenSearch 是提供搜索和分析功能的服务。一个索引包含多份文档和对应的字段映射。**别名**是供应用使用的稳定名字，可以调整它指向哪个实际索引。配套脚本创建随机前缀，假设这轮选到了 catalog-x。

| 名字 | 用途 | 是否有完整书名字段 |
| --- | --- | --- |
| catalog-x-v1 | 已经有两本书的旧索引 | 没有 |
| catalog-x-v2 | 用新规则建立的索引 | 有 |
| catalog-x | 应用发查询时使用的别名 | 取决于当前指向 |

先按配套 05-opensearch 在自己的隔离练习环境准备单节点服务，确认 `curl http://127.0.0.1:9201/` 返回产品信息。使用新的本机目录和假数据。若同时启动另一套搜索服务，先停掉自己的上一套实验，避免内部端口冲突。执行 `python migrate.py` 会一次完成迁移、切换、回切和验证。读下面四个步骤时打开文件对照。

## 第一步，用同一份输入建立两套检索结构

```python
title = {"type":"text"}
if exact:
    title["fields"] = {"raw":{"type":"keyword"}}
```

这是 `create(index, exact)` 里的核心几行。第一次调用 `create(old, False)`，if 内的赋值跳过。第二次调用 `create(new, True)`，字典里增加 fields，表示让 title 额外建立名为 raw 的子字段。text 可以按词查，keyword 默认按完整字符串精确查。写入文档时仍只给一份 title。`title.raw` 是查询使用的字段路径，不要求在原文中手动增加 raw。

文件里的 `find(index)` 固定使用下面的条件。

```python
query = {"bool":{"filter":[{"term":{"title.raw":"Blue Sea"}},
                           {"range":{"price":{"lte":2500}}}]}}
```

布尔过滤列表中的条件在此必须同时通过。完整书名等于 Blue Sea，同时价格小于或等于 2500。旧索引中根本没有 title.raw，所以虽然原文确实有 Blue Sea，第一次还是空结果。若意外以为没有原始文档，先用普通读取或检查映射验证。

## 第二步，让旧文档重新经过新规则

程序先创建新索引，再调用 `POST /_reindex?refresh=true`。传入的 source 指定旧索引，dest 指定新索引。复制依赖原文 `_source`。新索引预先建好映射，文档重新写进去时，标题才按新规则得到完整书名字段。`op_type: create` 要求目标里没有同 ID 文档才创建，避免不小心覆盖已有结果。

不要仅看到请求成功就切换。脚本同时验证 `copied["created"] == 2`，`not copied["failures"]` 表示失败列表为空。再分别调用 find，新索引应有 A，旧索引仍为空。这样能发现「数量正确但字段映射错了」的问题。

## 第三步，把读请求一起改到新索引

```python
def switch(source, dest):
    request("POST", "/_aliases", {"actions":[
        {"remove":{"index":source, "alias":alias}},
        {"add":{"index":dest, "alias":alias}}
    ]})
```

`source` 是原来指向的索引，`dest` 是接下来要使用的索引。两件事放在同一次别名更新请求里，原子切换这组别名动作。remove 只移除指向关系，原来的文档仍留在旧索引。别名切换没有把前面整段复制过程一起变成一个事务。

## 第四步，验证使用方真的经过别名

观察脚本输出。第一次 `switch(old, new)` 后 `find(alias)` 得到 A。把参数互换，别名改回 v1，查询又为空。最后重新切到 v2，恢复为 A。若应用一直直接写死 v1，这三次切换都改变不了它的查询结果。

<details>
<summary>独立推理　复制结束后、切换前，旧索引里的 A 从 2300 改到 2900。此时新索引会自动知道吗？</summary>

本例没有持续同步。新索引仍保存 2300，按价格上限仍会错误命中 A。可以在受控暂停写入的时间内完成迁移，或记录并回放复制期间的新增、改价和删除，再核对版本与查询结果。切换后若有新写入，同样要评估切回时的缺口。别名切回只改变查找位置，不会替你恢复这段数据。

</details>

[创建索引](https://docs.opensearch.org/latest/api-reference/index-apis/create-index/)　·　[重建索引](https://docs.opensearch.org/latest/api-reference/document-apis/reindex/)　·　[索引别名](https://docs.opensearch.org/latest/im-plugin/index-alias/)

## 换个情况，自己判断

OpenSearch 已把读取别名从 v1 切换到 v2。新查询能命中精确书名，旧应用依然查不到。发现旧程序的请求路径写死 v1，如何处理？

- **A**　只给 v2 换个显示名称，让两个版本看起来一样
- **B**　核验 v2 的数据和映射后，让应用通过约定的读取别名查询
- **C**　多切换几次别名，直连 v1 的请求自然会变成访问 v2

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 别名只影响访问该别名的请求。指定旧索引名会一直绕过切换。

**如果你选了 A**　显示名称相似无法改变真实目标，也无法给旧数据补上新的索引字段。

**如果你选了 C**　切换更新的是别名指向，不会改写客户端内写死的地址。

</details>

---

**继续动手**　[OpenSearch 给已有标题增加精确匹配，并演练回滚](../practice/05-opensearch/README.md)　·　[独立完成一道变式](../practice/05-opensearch/README.md#try-d0604)

**原始资料**　[docs.opensearch.org](https://docs.opensearch.org/latest/query-dsl/compound/bool/)

[← Apache Solr](solr.md)　·　[专题目录](README.md)
