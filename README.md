# 缓存与全文检索实战笔记

更新一件商品，让详情页和搜索页都看到新名称。沿着主数据、缓存和索引找到旧值可能留下的位置。

**第一次学**　[从保存文件、运行命令开始](learn/basics/README.md)　·　[看懂术语和符号](learn/basics/symbols.md)　·　[逐步看](learn/walk.md)　·　[第 1 篇　键值型存储，给一份价格取个能找回来的名字](learn/key-value.md)　·　[全部 9 篇讲解](learn/README.md)

**短路线**　[重现页面读到旧价格](learn/README.md)　手算第一次读取、再次读取和更新后的结果。自己排一次请求顺序，找出旧值从哪里回来。

一条改价操作，会影响详情页、搜索结果和分类数字。先在 SQLite、Redis、Memcached 之间复现旧价，再从手算倒排表走到三种真实检索服务。每章有独立输入，搜索服务可以逐个启动，无需一起安装运行。

第一次学习建议按 01 → 02 → 03 完成一次读写流程。负责分类筛选时加练 04，负责索引升级时加练 05。服务端示例在隔离 Linux 环境执行，Python 使用 3.12。搜索程序只用 Python 标准库。实验配置不适合公网。

[下载源码与笔记 ZIP](https://github.com/BuiltByChance/cache-search-practice/archive/refs/heads/main.zip)　·　[首次运行指南](https://github.com/BuiltByChance/web-protocols-review/blob/main/GETTING_STARTED.md)　·　[按词查找](practice/index.md)　·　[闭卷自测](practice/quiz.md)　·　[离线阅读](https://github.com/BuiltByChance/cache-search-practice/raw/refs/heads/main/workshop.html)　·　[18 个专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)

**5 章 · 9 个条目 · 9 道分项练习与对应解法 · 1 道改错挑战 · 1 项综合验收**

## 按技术从头看

先看讲解中的例子，做篇末情境题，对照三种说法的理由。再合上答案自己改一个条件，到配套实作对照源码。

**01　在 Redis 与 Memcached 复现一次旧价格回填**

[键值型存储](learn/key-value.md)　·　[缓存](learn/caching.md)　·　[旁路缓存](learn/cache-aside.md)　·　[Redis](learn/redis.md)　·　[Memcached](learn/memcached.md)

**02　从三条标题手算一次倒排索引**

[搜索引擎](learn/search-engine.md)

**03　Elasticsearch 把搜索框和筛选条件拆开**

[Elasticsearch](learn/elasticsearch.md)

**04　Solr 给搜索结果增加书架分类数**

[Apache Solr](learn/solr.md)

**05　OpenSearch 给已有标题增加精确匹配，并演练回滚**

[OpenSearch](learn/opensearch.md)

## 第一次动手

从仓库下载 ZIP 并解压。准备 Python 3，进入 [practice/02-index](practice/02-index/README.md)。

`python inverted.py`

**通过条件**　AND 检索命中 A 和 B，短语检索只命中 A。

## 改错挑战

**[重放一条老消息，已下架的书又被搜到了](practice/challenge/README.md)**　给缓存和检索投影加同一套业务版本规则，防止旧快照复活已删除文档。

在 `practice/challenge` 中先运行检查，观察失败再改代码。初始版本故意保留问题。Python 3.13。已验证初始实现触发失败，参考实现通过同一套 5 项检查。

## 让商品主数据、缓存和检索结果在变更后保持一致

各章以对应的章节文件夹为工作目录。先预测结果，再运行示例。完成章末的改写任务后，用下方综合练习检验自己能否脱离原代码。

| 章节 | 完成时能验证什么 | 验证范围 |
| --- | --- | --- |
| [01　在 Redis 与 Memcached 复现一次旧价格回填](practice/01-cache/README.md) | 能写出可计数的旁路缓存，重现一次旧值覆盖，按过期时间和业务要求选择读取策略。 | 实测 |
| [02　从三条标题手算一次倒排索引](practice/02-index/README.md) | 能预测同一组数据在精确字段、全文 AND 与短语查询下的结果。 | 实测 |
| [03　Elasticsearch 把搜索框和筛选条件拆开](practice/03-elastic/README.md) | 能为三个字段选类型，写出查询 DSL，用分析接口和命中 ID 解释看似矛盾的搜索结果。 | 实测 |
| [04　Solr 给搜索结果增加书架分类数](practice/04-solr/README.md) | 能建 core，定义 schema，分开写文本条件、过滤范围、返回字段、排序和分类统计。 | 实测 |
| [05　OpenSearch 给已有标题增加精确匹配，并演练回滚](practice/05-opensearch/README.md) | 能建立新映射，迁移存量文档，用别名切换查询，并判断回滚会不会漏数据。 | 实测 |

## 独立验收

把商品 A 的价格从 2300 改为 2700。设计一次从事务提交到详情缓存失效、索引刷新、分类数变化的完整验证。

1. 描述一条变更事件，至少含商品编号、价格、版本。模拟版本 8 比版本 7 先到，证明旧事件不能把数据改回去。
2. 让读者在索引更新前后分别查询「不高于 2500」。解释为何详情价与列表可能短暂不同，给出可观测指标和结算复核点。
3. 故意让更新索引失败一次。能根据主库或事件重放修正。重放第二次不得产生重复文档。提交旧值复现记录、恢复后的 ID 集合、分类计数和一条可以独立执行的回归断言。

## 怎样核对

每章开头注明实际验证的环境和边界。章内可展开概念回顾和原始资料。示例使用练习数据，真实系统还需根据版本、权限、容量与部署环境核对。

**离线复习**　解压后打开 `workshop.html`，点「入门 → 动手改代码」试运行简单的网页。可以在代码旁查语法、选择情境题答案并查看理由、在本机记录进度。首次装依赖和查阅外部资料可能需要网络。

## 接着练

[14　消息队列与事件流](https://github.com/BuiltByChance/messaging-streams-practice)　·　[17　服务监控、日志与前端观测](https://github.com/BuiltByChance/observability-practice)

[跨专题总目录](https://github.com/BuiltByChance/web-protocols-review/blob/main/WORKSHOPS.md)　·　[双窗口综合项目](https://github.com/BuiltByChance/web-protocols-review/blob/main/practice/project/README.md)
