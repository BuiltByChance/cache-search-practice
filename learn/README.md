# 缓存与全文检索 · 从头学

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)

更新一件商品，让详情页和搜索页都看到新名称。沿着主数据、缓存和索引找到旧值可能留下的位置。

## 先完成一件小事　重现页面读到旧价格

[Python 变量、缩进、列表、字典和循环](basics/python.md) → [键值型存储](key-value.md) → [缓存](caching.md) → [旁路缓存](cache-aside.md)

手算第一次读取、再次读取和更新后的结果。自己排一次请求顺序，找出旧值从哪里回来。

## 逐篇学习

第一次读代码，先按 [基础课目录](basics/README.md) 选择要补的写法。每篇开头给出本篇会用到的基础。遇到长程序先跟一组明确输入，看执行到哪一行时结果发生变化。每篇结尾有一道情境题，先选答案，再展开三种说法的理由，最后独立修改配套程序。

| 顺序 | 这篇解决什么问题 | 动手 |
| ---: | --- | --- |
| 01 | [键值型存储，给一份价格取个能找回来的名字](key-value.md) | [实作 01](../practice/01-cache/README.md#learn-d0401) · [自己试](../practice/01-cache/README.md#try-d0401) |
| 02 | [缓存能少查几次数据库，为什么命中时反而可能拿错价格](caching.md) | [实作 01](../practice/01-cache/README.md#learn-d0402) · [自己试](../practice/01-cache/README.md#try-d0402) |
| 03 | [旁路缓存，为什么数据库改完、缓存也删了，还是能看到旧价格](cache-aside.md) | [实作 01](../practice/01-cache/README.md#learn-d0403) · [自己试](../practice/01-cache/README.md#try-d0403) |
| 04 | [Redis 从四条命令到只允许第一位领取，再做一张排行榜](redis.md) | [实作 01](../practice/01-cache/README.md#learn-d0404) · [自己试](../practice/01-cache/README.md#try-d0404) |
| 05 | [Memcached 用一张版本标记拒绝过期的加价](memcached.md) | [实作 01](../practice/01-cache/README.md#learn-d0405) · [自己试](../practice/01-cache/README.md#try-d0405) |
| 06 | [搜索引擎怎样从三个书名里找出一句完整短语](search-engine.md) | [实作 02](../practice/02-index/README.md#learn-d0601) · [自己试](../practice/02-index/README.md#try-d0601) |
| 07 | [Elasticsearch 搜标题、查编号、卡价格上限，三件事为什么用三种写法](elasticsearch.md) | [实作 03](../practice/03-elastic/README.md#learn-d0602) · [自己试](../practice/03-elastic/README.md#try-d0602) |
| 08 | [Apache Solr 列表只显示一本，为什么旁边两个分类各有一本](solr.md) | [实作 04](../practice/04-solr/README.md#learn-d0603) · [自己试](../practice/04-solr/README.md#try-d0603) |
| 09 | [OpenSearch 给旧书库增加书名精确查找，切换后还可以切回来](opensearch.md) | [实作 05](../practice/05-opensearch/README.md#learn-d0604) · [自己试](../practice/05-opensearch/README.md#try-d0604) |

---

[专题首页](../README.md)　·　[从保存文件开始](basics/README.md)　·　[查语法](basics/symbols.md)　·　[逐步看](walk.md)　·　[按词找练习](../practice/index.md)　·　[闭卷自测](../practice/quiz.md)
