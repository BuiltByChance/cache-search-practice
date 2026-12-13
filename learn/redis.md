# Redis 从四条命令到只允许第一位领取，再做一张排行榜

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-cache/README.md)　·　[独立练习](../practice/01-cache/README.md#try-d0404)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[键值型存储](key-value.md)　·　[旁路缓存](cache-aside.md)

在上一节，价格保存在一个 Python 字典里。换成两个同时运行的程序，它们不会自动共享这个字典。Redis 是单独运行、接受命令的数据服务，主要在内存中操作数据。不同程序可以访问同一份键。值除了简单的字节串，还可以是集合、列表、带分数的有序集合等。

## 先弄清谁在等、谁在问

在个人隔离的 Linux 练习环境按 [Redis 安装说明](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/) 准备 redis-server 和 redis-cli。Windows 可以在自己的独立 Linux 测试环境内完成以下步骤。实验只用新实例与假数据，保持本机地址。若 6379 已有服务，另选空端口并在下面所有命令中同步调整。

终端一启动服务并保持打开。这个例子用完可以丢弃，因此关闭了两种磁盘持久化方式。

```sh
redis-server --bind 127.0.0.1 --port 6379 --save '' --appendonly no
```

`--bind` 限制监听地址。`--save ''` 将自动快照规则设为空，`--appendonly no` 关闭追加写入日志。快照在某个时刻保存数据，追加日志则记录用于恢复的写操作。示例用缓存，允许重建。需要长期保留的业务数据必须另行设计持久化、备份与恢复。

终端二输入 `redis-cli -h 127.0.0.1 -p 6379`。出现 Redis 的提示符后，一次输入下面一行。不要复制终端提示符。

```text
PING
GET demo:price:17
SET demo:price:17 2300
GET demo:price:17
```

新实例依次看到 PONG、(nil)、OK、"2300"。PING 测试往返。GET 只带键。SET 后面跟键和值，Redis 的字符串类型存的是字节序列，读回来显示为文本。`demo:price:17` 里的冒号是名字的一部分。第二个终端之外再开一个客户端，查询同一键也能读到 2300。

## 时间和覆盖是两项独立的规则

以下命令连续输入，前两条在 30 秒内完成。

```text
SET demo:claim:17 owner-1 NX EX 30
SET demo:claim:17 owner-2 NX EX 30
GET demo:claim:17
TTL demo:claim:17
TTL demo:price:17
TTL demo:missing
```

- `NX` 表示键不存在时才写。`EX 30` 让这次写入从成功时起有效 30 秒。两个要求一起放进一条命令，避免先检查再设置时被别的客户端抢先。
- 第一位得到 OK。第二位遇到已有键，看到 (nil)，没有覆盖。GET 读到 owner-1。
- TTL 查看剩余秒数。第一条根据你输入的速度变化。价格键没有有效期，返回 -1。不存在的键返回 -2。等超过 30 秒再查领取键，应当也返回 -2。

这里保护了「同一时刻仅在键不存在时写入」这一步。30 秒后第一位还在工作，第二位也可能领取。如果第一位随后无条件删除这个键，会删到第二位的记录。不可据此直接搭建保护真实支付或库存的分布式锁。

## 在 Python 里写同样的四个动作

进入配套 01-cache 文件夹，按 Python 环境课安装 `python -m pip install -r requirements.txt`。保持服务运行，保存为 `claim.py`，执行 `python claim.py`。

```python
from uuid import uuid4
import redis

r = redis.Redis(host="127.0.0.1", port=6379, socket_timeout=2)
key = "demo:" + uuid4().hex
try:
    first = r.set(key, "owner-1", nx=True, ex=30)
    second = r.set(key, "owner-2", nx=True, ex=30)
    print(first, second)
    print(r.get(key), r.ttl(key))
finally:
    r.close()
```

`redis.Redis(...)` 创建客户端，`socket_timeout=2` 限制网络读写的等待时间。随机键让各次实验互不干扰。`nx=True` 是布尔开关，`ex=30` 的单位是秒。常见结果为 `True None`，接下来有 `b'owner-1'` 和剩余秒数。b 前缀表示字节串。可用 `.decode()` 把确实存在的 UTF-8 字节转换成普通文字。`finally` 表示即使前面抛出异常也要执行收尾。关闭连接不会立刻删除服务器里的键。

## 从一个值走到有序集合

店长还想显示售出件数最多的两种商品。键现在指向一个有序集合，里面每个成员有一个分数。回到 redis-cli，用新练习键执行一次。

```text
ZADD demo:board 2 A 3 B 1 C
ZRANGE demo:board 0 1 REV WITHSCORES
ZINCRBY demo:board 3 A
ZRANGE demo:board 0 1 REV WITHSCORES
```

`ZADD` 后按「分数、成员」成对写入。第一次 A 为 2，B 为 3，C 为 1。`ZRANGE` 中起点 0、终点 1 **包含终点**，即前两名。REV 要求倒序，WITHSCORES 把分数也带回来。先看到 B 3、A 2。`ZINCRBY` 给 A 加 3 分，再取就变成 A 5、B 3。给已有成员再次 ZADD 默认是设置分数，并不会把输入值再加一次。

接着运行配套的 price.py 和 atomic.py 时还要按下一篇启动 Memcached。结束后在客户端输入 `QUIT`，回终端一用 Ctrl+C 停止自己的实验进程。

<details>
<summary>独立题　价格要从 2300 改为 2500，过期时间保留。写普通 SET 会发生什么？</summary>

先用 `SET demo:offer 2300 EX 60`，立刻执行 `SET demo:offer 2500`，再查 TTL 会看到 -1。普通 SET 成功覆盖时清掉了原来的过期时间。重新创建带时限的键，在有效期内用 `SET demo:offer 2500 XX KEEPTTL` 再查。XX 要求已经存在，KEEPTTL 保留原来的剩余时间。若早已过期，XX 会阻止新建。

</details>

[SET 的选项](https://redis.io/docs/latest/commands/set/)　·　[TTL 返回值](https://redis.io/docs/latest/commands/ttl/)　·　[有序集合](https://redis.io/docs/latest/develop/data-types/sorted-sets/)　·　[Python 客户端](https://redis.io/docs/latest/develop/clients/redis-py/)

## 换个情况，自己判断

空键首次用 SET claim A NX EX 30 成功。5 秒后执行 SET claim B NX EX 30，紧接着 GET claim。结果是什么？

- **A**　第二次一定成功，读到 B
- **B**　第二次条件写入不成功，仍读到 A
- **C**　读到空，因为 EX 30 表示 30 毫秒

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** NX 要求键还不存在。5 秒时 A 仍有效，B 不能覆盖它。

**如果你选了 A**　普通 SET 可以覆盖已有值，加入 NX 后必须先满足键不存在这一条件。

**如果你选了 C**　EX 使用秒作为单位。经过 5 秒还没到这次的有效期。

</details>

---

**继续动手**　[在 Redis 与 Memcached 复现一次旧价格回填](../practice/01-cache/README.md)　·　[独立完成一道变式](../practice/01-cache/README.md#try-d0404)

**原始资料**　[redis.io · 1](https://redis.io/docs/latest/develop/data-types/sorted-sets/)　·　[redis.io · 2](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)

[← 旁路缓存](cache-aside.md)　·　[专题目录](README.md)　·　[Memcached →](memcached.md)
