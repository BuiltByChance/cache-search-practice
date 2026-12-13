# 改错挑战 · 重放一条老消息，已下架的书又被搜到了

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)

**目标**　给缓存和检索投影加同一套业务版本规则，防止旧快照复活已删除文档。

**实测**　Python 3.13。已验证初始实现触发失败，参考实现通过同一套 5 项检查。

## 先复现失败

工作目录 `practice/challenge`。运行环境为 Python 3.10+ 标准库。初始文件特意保留了问题，第一次出现失败属于预期。只改 [work.py](work.py)，保留 [检查程序](check.py) 作为对照。

主库里 A 已到版本 8，售价 2600，列表页仍显示版本 7 的 2100。下架后重放旧更新，书又出现了。用三个字典模拟每个书号的最高版本、详情缓存和检索价格。这样可以单独检查更新规则，实际的 Redis、Elasticsearch 等操作在正文中练习。

```sh
python check.py
```

修好后用 `python check.py --answer` 对照。Windows 也可用 `py -3` 代替 python。

## 写下预测后再改

1. `apply(versions, cache, index, sku, version, price)` 接收当前书号的一份完整快照。版本是从 1 开始的递增整数，价格为非负整数分。`None` 表示已下架，0 表示免费。
2. 新版本到达时，删除相应缓存，按书号更新或删除索引价格，记录该书号目前已处理的版本并返回 True。重复或更旧的事件返回 False，所有状态保持不动。
3. 思考当索引文档不复存在时，还能从哪里知道旧事件不应再写回？一本书下架后，另一版重新上架能否处理？

**[work.py](work.py)**

```python
def apply(versions, cache, index, sku, version, price):
    if version <= versions.get(sku, 0):
        return False
    if price:
        index[sku] = price
        versions[sku] = version
    else:
        index.pop(sku, None)
        versions.pop(sku, None)
    return True
```

## 对照答案

<details>
<summary>先尝试自己修好，再展开看原因和参考代码</summary>

最高已处理版本的生命周期独立于当前可见文档。删除后保留版本信息，旧更新就无法让书复活。只有更高版本才能显式重新上架。模型把操作串行执行，假设都成功。跨系统部署要处理并发原子比较、失效失败、索引刷新延迟和重放保留期限。不要把三个字典同时变化误认为远程服务之间有事务保证。

**[answer.py](answer.py)**

```python
def apply(versions, cache, index, sku, version, price):
    if version <= versions.get(sku, 0):
        return False
    cache.pop(sku, None)
    if price is None:
        index.pop(sku, None)
    else:
        index[sku] = price
    versions[sku] = version
    return True
```

</details>

## 再加一条测试

模拟索引写入失败一次。不要在写入成功前就把版本推进到不可重试。再测试相同版本重试能完成缺少的一步，重复投递不会产生第二篇文档。

[Elasticsearch 写入与版本](https://www.elastic.co/guide/en/elasticsearch/reference/current/docs-index_.html)　·　[Redis 删除键](https://redis.io/docs/latest/commands/del/)

**回到对应章节**　[01-cache](../01-cache/README.md)　·　[02-index](../02-index/README.md)　·　[03-elastic](../03-elastic/README.md)　·　[05-opensearch](../05-opensearch/README.md)

---

**全部文件**　[answer.py](answer.py)　·　[check.py](check.py)　·　[work.py](work.py)

[专题首页](../../README.md)　·　[技术索引](../index.md)　·　[闭卷自测](../quiz.md)
