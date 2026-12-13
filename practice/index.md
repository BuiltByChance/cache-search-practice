# 缓存与全文检索 · 技术与任务对照

[回到专题首页](../README.md)　·　[闭卷自测](quiz.md)

按技术名搜索，点左栏进入对应操作。右栏直达规范、官方手册、维护方文档或原始论文。

[改错挑战 · 重放一条老消息，已下架的书又被搜到了](challenge/README.md)

## [01　在 Redis 与 Memcached 复现一次旧价格回填](01-cache/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [键值型存储（Key-value Store）](01-cache/README.md#learn-d0401) | [做题](01-cache/README.md#try-d0401) | [redis.io](https://redis.io/docs/latest/develop/using-commands/keyspace/)　·　[docs.memcached.org](https://docs.memcached.org/) |
| [缓存（Caching）](01-cache/README.md#learn-d0402) | [做题](01-cache/README.md#try-d0402) | [AWS](https://aws.amazon.com/caching/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) |
| [旁路缓存（Cache-Aside）](01-cache/README.md#learn-d0403) | [做题](01-cache/README.md#try-d0403) | [Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside) |
| [Redis](01-cache/README.md#learn-d0404) | [做题](01-cache/README.md#try-d0404) | [redis.io · 1](https://redis.io/docs/latest/develop/data-types/sorted-sets/)　·　[redis.io · 2](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) |
| [Memcached](01-cache/README.md#learn-d0405) | [做题](01-cache/README.md#try-d0405) | [docs.memcached.org · 1](https://docs.memcached.org/userguide/)　·　[docs.memcached.org · 2](https://docs.memcached.org/protocols/basic/) |

## [02　从三条标题手算一次倒排索引](02-index/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [搜索引擎（Search Engine）](02-index/README.md#learn-d0601) | [做题](02-index/README.md#try-d0601) | [docs.opensearch.org](https://docs.opensearch.org/latest/analyzers/)　·　[elastic.co](https://www.elastic.co/docs/solutions/search/full-text/how-full-text-works) |

## [03　Elasticsearch 把搜索框和筛选条件拆开](03-elastic/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Elasticsearch](03-elastic/README.md#learn-d0602) | [做题](03-elastic/README.md#try-d0602) | [elastic.co](https://www.elastic.co/docs/reference/query-languages/query-dsl/query-dsl-term-query) |

## [04　Solr 给搜索结果增加书架分类数](04-solr/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [Apache Solr](04-solr/README.md#learn-d0603) | [做题](04-solr/README.md#try-d0603) | [solr.apache.org](https://solr.apache.org/guide/solr/latest/query-guide/faceting.html) |

## [05　OpenSearch 给已有标题增加精确匹配，并演练回滚](05-opensearch/README.md)

| 技术或概念 | 动手验证 | 资料 |
| --- | --- | --- |
| [OpenSearch](05-opensearch/README.md#learn-d0604) | [做题](05-opensearch/README.md#try-d0604) | [docs.opensearch.org](https://docs.opensearch.org/latest/query-dsl/compound/bool/) |
