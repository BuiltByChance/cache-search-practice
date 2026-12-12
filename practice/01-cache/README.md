# 01　在 Redis 与 Memcached 复现一次旧价格回填

[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-index/README.md)

**验收目标**　能写出可计数的旁路缓存，重现一次旧值覆盖，按过期时间和业务要求选择读取策略。

**实测**　Redis 7.0.15、Memcached 1.6.24、Python 3.12、SQLite。验证两次命中路径、更新失效、延迟回填、实际到期、NX 与 CAS

## 给价格定义一个键

<a id="learn-d0401"></a><a id="learn-d0402"></a><a id="learn-d0403"></a>

<details>
<summary>先修回顾与原始资料 · 键值型存储 / 缓存 / 旁路缓存</summary>

**键值型存储（Key-value Store）**　系统通过唯一键直接定位一个值。值可以是序列化的内容，也可以是引擎支持的数据结构。常用读取条件决定键中应该放哪些信息。

[redis.io](https://redis.io/docs/latest/develop/using-commands/keyspace/)　·　[docs.memcached.org](https://docs.memcached.org/)

**缓存（Caching）**　缓存把重复访问且可重建的结果保存在读取成本更低的位置。命中率表示从缓存直接得到结果的请求占比，过期和淘汰会引发重新加载。

[AWS](https://aws.amazon.com/caching/)　·　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)

**旁路缓存（Cache-Aside）**　由应用先查缓存，未命中时从数据源读取并回填。写入时常先提交数据库更新，再删除对应缓存，让后续请求按需加载。

[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)

</details>

把商品 17 的价格存成整数分。数据库记录权威值，缓存保存能从数据库重建的副本。键里带上业务对象、编号、单位和格式版本。本例再加随机前缀，避免几次练习互相影响。如果币种、店铺或会员身份也会改变价格，就必须把相应维度纳入键，或只缓存统一基础价。

| 请求 | 先查哪里 | 下一步 | 本次 SQL 读取次数 |
| --- | --- | --- | --- |
| 首次读 | 缓存未命中 | 查库，写缓存及有效期 | 1 |
| 再读 | 命中 | 解码成分，返回 | 0 |
| 改价 | 更新数据库 | 提交后删除键 | 0 |
| 改后再读 | 缓存未命中 | 回源并重新填充 | 1 |

旁路缓存由应用决定什么时候回源和失效。它允许缓存被清空，前提是数据库能承受相应的回源流量。`0` 是有效价格，要用 `is not None` 判断命中。缓存命中率若只看前三次读，是 1/3。写操作不进入分母。

## 先在回环地址起两个服务

在独立 Linux 环境用普通用户，分别打开两个终端。安装 Redis Server 与 Memcached 后执行。使用练习空实例，不开启公网访问，无需持久化。

```sh
redis-server --bind 127.0.0.1 --port 6379 --save '' --appendonly no
```

```sh
memcached -l 127.0.0.1 -p 11211 -U 0 -m 32
```

第三个终端切到本章目录。Windows 用户可在独立 Linux 测试环境运行整套命令，以便三个终端共享同一个回环网络。

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python price.py
python atomic.py
```

**[price.py](price.py)**

```python
"""只操作本地回环上的随机练习键，SQLite 是价格的权威来源。"""
import sqlite3
import time
import uuid
import redis
from pymemcache.client.base import Client

def exercise(name, cache, put):
    prefix = "lab:" + uuid.uuid4().hex + ":product:17"
    key = prefix + ":price-cents:v1"
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE products (id INTEGER PRIMARY KEY, price INTEGER)")
    db.execute("INSERT INTO products VALUES (17, 2300)")
    db.commit()
    reads = 0

    def from_db():
        nonlocal reads
        reads += 1
        return db.execute("SELECT price FROM products WHERE id=17").fetchone()[0]

    def price():
        hit = cache.get(key)
        if hit is not None:
            return int(hit)
        n = from_db()
        put(key, str(n), 30)
        return n

    def update(n):
        with db:
            db.execute("UPDATE products SET price=? WHERE id=17", (n,))
        cache.delete(key)  # 事务提交之后失效

    try:
        cold, hot = price(), price()
        assert cold == hot == 2300 and reads == 1
        update(2500)
        new = price()
        assert new == 2500 and reads == 2
        print(name, [cold, hot, new], "database reads", reads)

        # A 未命中并读到旧值，B 提交并失效，A 较晚完成回填
        cache.delete(key)
        delayed = from_db()
        update(2700)
        put(key, str(delayed), 2)
        stale = price()
        assert stale == 2500 and from_db() == 2700
        deadline = time.monotonic() + 6
        while cache.get(key) is not None:
            if time.monotonic() > deadline:
                raise TimeoutError("key did not expire")
            time.sleep(.05)
        fresh = price()
        print(name, "delayed refill", stale, "after expiry", fresh)
        assert fresh == 2700
    finally:
        cache.delete(key)
        db.close()
        cache.close()

r = redis.Redis(host="127.0.0.1", port=6379, socket_timeout=2)
exercise("Redis", r, lambda k, v, ttl: r.set(k, v, ex=ttl))
m = Client(("127.0.0.1", 11211), connect_timeout=2, timeout=2, default_noreply=False)
exercise("Memcached", m, lambda k, v, ttl: m.set(k, v, expire=ttl))
```

## 先提交再删键，为什么还会读到旧值

两个服务都应输出 `[2300, 2300, 2500] database reads 2`。后半段用确定的交错顺序替代碰运气的并发测试。A 未命中，查到 2500，准备填充。B 先改到 2700，提交并删键。A 比 B 晚完成，写入旧值 2500。另一个读者在有效期内会读到 2500，过期后重新读取才变成 2700。程序用带截止时间的循环检查真正到期，避免假定服务器时钟精确到毫秒。

**失效的边界**　TTL 从回填时开始算。一个拖延很久的旧读者可以在提交后很久才填回去。删除失败、缓存驱逐和穿透是三类问题，分别要有可靠的失效补偿、回源限流和缺失结果策略。高并发热点可把同一键的同时未命中合并为一次查询。结算必须按业务要求在权威存储中核价。仅有 TTL 无法提供强一致性。

## 两种原子条件怎么选

<a id="learn-d0404"></a><a id="learn-d0405"></a>

<details>
<summary>先修回顾与原始资料 · Redis / Memcached</summary>

**Redis**　Redis 是以内存为主的数据结构存储，可以缓存结果，也可以通过有序集合等结构直接维护业务数据。有序集合里的成员唯一，按分值排序。

[redis.io · 1](https://redis.io/docs/latest/develop/data-types/sorted-sets/)　·　[redis.io · 2](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

**Memcached**　Memcached 在内存中按键保存小块数据，适合缓存查询结果和渲染片段。应用负责把对象编码为值，并在未命中时重新生成。

[docs.memcached.org · 1](https://docs.memcached.org/userguide/)　·　[docs.memcached.org · 2](https://docs.memcached.org/protocols/basic/)

</details>

**[atomic.py](atomic.py)**

```python
import uuid
import redis
from pymemcache.client.base import Client

k = "demo:" + uuid.uuid4().hex
r = redis.Redis(host="127.0.0.1", port=6379, socket_timeout=2)
m = Client(("127.0.0.1", 11211), timeout=2, connect_timeout=2, default_noreply=False)
try:
    first = r.set(k, "owner-1", nx=True, ex=30)
    second = r.set(k, "owner-2", nx=True, ex=30)
    assert first and not second and r.get(k) == b"owner-1"
    print("Redis claimant", r.get(k), "seconds left", r.ttl(k))

    m.set(k, b"2300", expire=30)
    v, old = m.gets(k)
    m.set(k, b"2500", expire=30)
    stale = m.cas(k, b"2350", old, expire=30)
    current, token = m.gets(k)
    fresh = m.cas(k, str(int(current) + 50).encode(), token, expire=30)
    assert v == b"2300" and stale is False and fresh and m.get(k) == b"2550"
    print("Memcached old/current CAS", stale, fresh, m.get(k))
finally:
    r.delete(k)
    m.delete(k)
    r.close()
    m.close()
```

- Redis 的 `SET k v NX EX 30` 在键不存在时才写入，同时带过期时间。第一位成功，第二位失败。TTL 返回剩余秒数，-1 表示没有过期时间，-2 表示键不存在。这里观察一次条件写，不能据此认定已经有可用于生产的分布式锁。持有者可能在工作期间过期，清理时也不能删除后来者的值。
- Memcached 的 `gets` 返回值和 CAS 标记。先读 2300，另一次写改成 2500。拿旧标记写 2350 应返回 False。重新读取后按 2500 加 50，用当前标记写入得到 2550。标记只保护当前缓存项，无法与外部 SQL 提交形成一个事务。客户端关闭 noreply 才能检查服务响应。
- 两者都能存字节串和设置有效期。需要集合、计数排行、脚本或其他数据结构时，查看 Redis 对应命令。只需要易失的小对象与条件覆盖时，Memcached 的简单操作就能解决许多问题。其秒数超过 30 天会按绝对时间处理，别把一年秒数直接当相对时间传入。

## 独立练习

1. 把一次改价设为 0，增加一次读并断言回源次数不增加。
2. 只停掉当前练习中的一个缓存实例，处理连接类异常，限制超时时间，让读请求走数据库。记录降级计数并避免无限重试。恢复服务后先核对旧键的风险。
3. 在业务层加「刚完成改价的用户要求至少版本 8」的场景。缓存返回版本 7 时跳过它，回到能读到已提交结果的主库。为同一条记录同时保存价格与版本，并写一条旧回填测试。

完成后 Ctrl+C 停止两个实验服务。[Redis 旁路缓存](https://redis.io/docs/latest/develop/use-cases/cache-aside/) · [SET](https://redis.io/docs/latest/commands/set/) · [TTL](https://redis.io/docs/latest/commands/ttl/) · [Memcached 协议](https://docs.memcached.org/protocols/basic/) · [pymemcache](https://pymemcache.readthedocs.io/en/latest/getting_started.html)

---

[专题首页](../../README.md)　·　[按词找练习](../index.md)　·　[本章自测](../quiz.md#quiz-01)　·　[下一章 →](../02-index/README.md)
