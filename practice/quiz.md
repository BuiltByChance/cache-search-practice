# 缓存与全文检索 · 自测

[回到专题首页](../README.md)　·　[按词找练习](index.md)

先回答，再展开核对。能解释原理后，回到对应小节，改动一个输入或条件，预测并检查结果。

[改错挑战 · 重放一条老消息，已下架的书又被搜到了](challenge/README.md)

<a id="quiz-01"></a>

## [01　在 Redis 与 Memcached 复现一次旧价格回填](01-cache/README.md)

**1**　为什么按编号读取的键不能顺便解决按标题搜索？

<details>
<summary>展开核对</summary>

**[键值型存储（Key-value Store）](01-cache/README.md#learn-d0401)**　系统通过唯一键直接定位一个值。值可以是序列化的内容，也可以是引擎支持的数据结构。常用读取条件决定键中应该放哪些信息。

同一商品有中英文两份介绍，用 `product:42:zh` 和 `product:42:en` 分别定位，避免两个版本互相覆盖。

若需求变成“搜索所有标题含咖啡的商品”，只知道商品编号与语言的键很难直接回答，需要另建检索结构。

[用具体任务验证](01-cache/README.md#try-d0401)

</details>

**2**　命中率升到 99% 后，为何仍要跟踪数据更新多久才能被用户看到？

<details>
<summary>展开核对</summary>

**[缓存（Caching）](01-cache/README.md#learn-d0402)**　缓存把重复访问且可重建的结果保存在读取成本更低的位置。命中率表示从缓存直接得到结果的请求占比，过期和淘汰会引发重新加载。

1000 次详情请求有 950 次命中，在每次未命中都回源一次的简化条件下，命中率为 95%，数据源承担 50 次查询。

命中率无法说明结果是否新鲜。还需测量过期时间、允许的陈旧程度和未命中时的响应延迟。

[用具体任务验证](01-cache/README.md#try-d0402)

</details>

**3**　采用先更新后删除，为什么仍然可能短暂读到旧价格？

<details>
<summary>展开核对</summary>

**[旁路缓存（Cache-Aside）](01-cache/README.md#learn-d0403)**　由应用先查缓存，未命中时从数据源读取并回填。写入时常先提交数据库更新，再删除对应缓存，让后续请求按需加载。

若先删除缓存，再更新数据库，并发读可能赶在更新前读到旧价并写回。反过来先更新再删除，可缩短这一类旧值驻留的时间。

即使先更新再删除，之前开始的慢查询也可能最后回填旧数据。过期策略与一致性要求仍需单独设计。

[用具体任务验证](01-cache/README.md#try-d0403)

</details>

**4**　把分数改为 12 后成员数会增加吗？如果该记录不可重建，还需考虑什么？

<details>
<summary>展开核对</summary>

**[Redis](01-cache/README.md#learn-d0404)**　Redis 是以内存为主的数据结构存储，可以缓存结果，也可以通过有序集合等结构直接维护业务数据。有序集合里的成员唯一，按分值排序。

先执行 `ZADD rank 10 alice`，再执行 `ZADD rank 12 alice`，集合仍只有一个成员，分值变为 12。

若排行榜能从比赛记录重建，可以按缓存运营。若这里保存唯一记录，就要评估 RDB 快照、AOF 日志和故障后可接受的数据损失。

[用具体任务验证](01-cache/README.md#try-d0404)

</details>

**5**　为条目设置 31 天寿命时，为什么单纯把天数乘以 86400 可能出错？

<details>
<summary>展开核对</summary>

**[Memcached](01-cache/README.md#learn-d0405)**　Memcached 在内存中按键保存小块数据，适合缓存查询结果和渲染片段。应用负责把对象编码为值，并在未命中时重新生成。

缓存个人简介时设置 600 秒有效期。用户更新简介后主动删除对应键，下次读取就会重新从数据库加载。

基础文本协议中，超过 30 天的过期参数按 Unix 时间戳解释。直接传入 31 天的秒数可能让条目立刻过期。

[用具体任务验证](01-cache/README.md#try-d0405)

</details>

<a id="quiz-02"></a>

## [02　从三条标题手算一次倒排索引](02-index/README.md)

**6**　原文中能看见某个词，为什么搜索时仍可能找不到？

<details>
<summary>展开核对</summary>

**[搜索引擎（Search Engine）](02-index/README.md#learn-d0601)**　全文检索通常先用分析器切分并规范化文本，再建立从词项到文档的倒排索引。查询时用适配的分析器得到词项，查找候选文档并计算相关性。

若两件商品标题都含 `Blue`，分析器将其转为小写，则词项 `blue` 会指向两个文档编号。检索时可直接利用这份对应关系。

分词与大小写规则会改变入索引的词项。核查漏搜时，先对照文档和查询各自产生的词项。

[用具体任务验证](02-index/README.md#try-d0601)

</details>

<a id="quiz-03"></a>

## [03　Elasticsearch 把搜索框和筛选条件拆开](03-elastic/README.md)

**7**　精确查编号和全文查标题，为何应当选不同的字段映射？

<details>
<summary>展开核对</summary>

**[Elasticsearch](03-elastic/README.md#learn-d0602)**　Elasticsearch 的 `match` 会分析输入文本再查询，`term` 面向已经写入索引的精确词项。字段映射决定了原始内容会怎样进入索引。

标题 `Blue Mug` 按标准分析器存入 `text` 字段后形成 `blue` 和 `mug`。用整个 `Blue Mug` 做 `term` 查询通常找不到这条记录。

对商品编号或需完整匹配的字符串，可准备 `keyword` 字段并核对规范化配置。标题关键词检索通常选 `match`。

[用具体任务验证](03-elastic/README.md#try-d0602)

</details>

<a id="quiz-04"></a>

## [04　Solr 给搜索结果增加书架分类数](04-solr/README.md)

**8**　只有 10 个商品，为什么标签分面的计数之和可以达到 15？

<details>
<summary>展开核对</summary>

**[Apache Solr](04-solr/README.md#learn-d0603)**　Solr 的分面检索（Faceting）在查询匹配的文档范围内，按字段值等条件分类并统计各组数量，常用于结果页的筛选栏。

搜到 10 个杯子，按品牌字段分面，得到 A 品牌 6 个、B 品牌 4 个。再筛选现货后，分面计数会随结果范围改变。

若一个商品有多个标签，它可以同时进入多个分面桶。直接把各桶计数相加可能超过匹配文档总数。

[用具体任务验证](04-solr/README.md#try-d0603)

</details>

<a id="quiz-05"></a>

## [05　OpenSearch 给已有标题增加精确匹配，并演练回滚](05-opensearch/README.md)

**9**　只加了品牌偏好，为什么仍会看到别的品牌？

<details>
<summary>展开核对</summary>

**[OpenSearch](05-opensearch/README.md#learn-d0604)**　OpenSearch 的 `bool` 查询组合多个条件。`must` 要求匹配并参与评分，`filter` 限制范围且不计分，`should` 可表达偏好或按设置要求满足一定项数。

检索蓝色杯子，用 `must` 查标题，用 `filter` 排除无库存项，用 `should` 给偏好品牌加分。其他在售品牌仍可能入选。

已有 `must` 或 `filter` 时，默认可以不满足任何 `should`。若至少要匹配一个偏好条件，应显式设置 `minimum_should_match` 为 1。

[用具体任务验证](05-opensearch/README.md#try-d0604)

</details>
