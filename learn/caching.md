# 缓存能少查几次数据库，为什么命中时反而可能拿错价格

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-cache/README.md)　·　[独立练习](../practice/01-cache/README.md#try-d0402)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

[先猜结果，再一步步核对](walk.md#walk-ttl)

**需要时回看**　[键值型存储](key-value.md)

商品详情被打开很多次，价格一天只改几次。每个请求都去数据库取同一行会重复做工作。可以把刚查出的结果暂存在更近或更便宜的位置，下一次在允许的时间内直接用。这份为了重复利用而保存的结果叫缓存。

## 用手拨动的时钟做实验

把下面写成 `clock_price.py`，运行 `python clock_price.py`。每次调用自己提供现在是第几秒，程序不需要真的等 10 秒。主记录与缓存用两个独立的字典表示。

```python
database = {17: 2300}
cache = {}
reads = 0

def price(sku, now):
    global reads
    item = cache.get(sku)
    if item is not None and now < item["end"]:
        print(now, "hit", item["value"])
        return item["value"]
    reads += 1
    value = database[sku]
    cache[sku] = {"value": value, "end": now + 10}
    print(now, "miss", value)
    return value

price(17, 0)
price(17, 3)
database[17] = 2500
price(17, 7)
price(17, 10)
print("database reads", reads)
```

`global reads` 表示函数里的 reads 指外面那个计数变量，要重新给它赋值。`cache.get(sku)` 可能拿到字典，也可能什么都没有。`and` 先算左边，若左边为假就不用再读右边，因此在 item 为 None 时不会去取它的 end 字段。`return` 将结果交给调用者，同时结束函数。

我们把有效期定为写入后 10 秒，这段存活时间也叫 TTL。`now < end` 在恰好相等时为假。该模型在读的时候判断过期，不会在后台主动删除旧记录。

| 时间 | 数据库价格 | 读取结果 | 原因 | 累计查库次数 |
| ---: | ---: | ---: | --- | ---: |
| 0 | 2300 | 2300 | 缓存为空，未命中，存到第 10 秒前 | 1 |
| 3 | 2300 | 2300 | 命中，直接返回 | 1 |
| 7 | 2500 | 2300 | 命中，但这是旧价格 | 1 |
| 10 | 2500 | 2500 | 到期，重新取值 | 2 |

## 读懂命中率和新鲜度

四次读取，两次命中，命中率等于 2 除以 4，即 50%。改数据库价格那一步是写入，不算进这四次。两次命中里只有一次给出了当时的新价格。因此即使命中率很高，也需要单独问「用户是否看到了允许范围内的旧数据」。

把 `now + 10` 改成 `now + 4`。第 7 秒已经过期，重新读到 2500，并保存至第 11 秒之前。第 10 秒反而命中。查库次数仍为 2，用户却没有在第 7 秒看到旧价。再改成 `now + 1`，四次都查库。有效期要结合访问间隔和业务容忍度决定。

## 三种看起来都像「没取到」的情况

第一次访问时从未有过这条记录，叫冷启动未命中。超过有效期后不能再使用它，叫过期。容量有限时服务为了腾空间提前移走某些缓存项，叫驱逐。遇到上述情况，应用应该能从权威数据源重建。如果大量请求同时需要重建，数据库可能突然承受很大压力，可把同一个键的并发查询合并，控制同时回源的数量。

<details>
<summary>试着修补　保留 10 秒有效期，要求本次改价后第 7 秒就拿到新值。</summary>

在 `database[17] = 2500` 后马上写 `cache.pop(17, None)`。第二个参数表示本来就没有键也无需报错。第 7 秒未命中，读到 2500，重新保存到第 17 秒前。第 10 秒命中。这种办法在单条执行路线下可行，下一篇将安排另一个较慢的请求把旧值重新填回来。

</details>

## 换个情况，自己判断

假设缓存初始为空，第一次查完写入，60 秒过期且命中不续期。第 0、10、40、70 秒读同一商品，中间没有其他操作。要查几次数据库？

- **A**　1 次
- **B**　4 次
- **C**　2 次

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 第 0 秒未命中，第 10 和 40 秒复用同一份结果。到第 70 秒已经过期，需要重新加载。

**如果你选了 A**　只有命中时重置有效期等其他规则才可能把首次结果保留到第 70 秒，本题明确没有续期。

**如果你选了 B**　查询请求共有四次，但第二、第三次都从有效缓存中取得结果。

</details>

---

**继续动手**　[在 Redis 与 Memcached 复现一次旧价格回填](../practice/01-cache/README.md)　·　[独立完成一道变式](../practice/01-cache/README.md#try-d0402)

**原始资料**　[AWS](https://aws.amazon.com/caching/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)

[← 键值型存储](key-value.md)　·　[专题目录](README.md)　·　[旁路缓存 →](cache-aside.md)
