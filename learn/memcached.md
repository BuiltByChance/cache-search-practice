# Memcached 用一张版本标记拒绝过期的加价

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-cache/README.md)　·　[独立练习](../practice/01-cache/README.md#try-d0405)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[键值型存储](key-value.md)　·　[旁路缓存](cache-aside.md)

运营甲读到价格是 2300 分，准备增加 50 分。运营乙先把它改到了 2500。若甲直接把事先算好的 2350 写回去，乙的修改就丢了。Memcached 提供一种有条件的替换，能帮你判断「我上次读完以后，这一项有没有被别人改过」。

Memcached 是通过网络读写的小型对象缓存服务。使用者提供键、值和有效期等信息，服务不理解这里存的是商品价格。容量紧张时已有内容可能被驱逐，重启后也不能把它当唯一的数据来源。下面只演示缓存项如何更新，最终成交价格仍应核对数据库。

## 创建一个仅本机可访问的练习实例

按 [官方安装指引](https://github.com/memcached/memcached/wiki/Install) 在独立 Linux 环境准备 Memcached。用普通用户在第一个终端运行下列命令，保留窗口。

```sh
memcached -l 127.0.0.1 -p 11211 -U 0 -m 32
```

`-l` 是监听地址，`-p` 是 TCP 端口，`-U 0` 关闭本实验不需要的 UDP 服务，`-m 32` 给缓存条目设置 32 MB 的内存额度。若端口已使用，先确认进程来源，给自己的新实验另选端口，不要去清空已有缓存。

另开终端，进入 01-cache，启用 Python 练习环境后执行 `python -m pip install -r requirements.txt`。将以下两段依次放进同一个 `cas_price.py`。

```python
from uuid import uuid4
from pymemcache.client.base import Client

cache = Client(("127.0.0.1", 11211), timeout=2,
               connect_timeout=2, default_noreply=False)
key = "demo:" + uuid4().hex
cache.set(key, b"2300", expire=30)
price, old = cache.gets(key)
print(price, old is not None)
```

`Client((...))` 的内层小括号把主机和端口装成一个元组，外层小括号调用构造函数。两个 timeout 分别限制后续操作和连接的等待秒数。`default_noreply=False` 表示要求服务器回答，这样才能知道条件写入是否被拒绝。

`b"2300"` 是四个数字字符对应的字节，`expire=30` 让这一项在 30 秒后过期。普通 `get` 只拿值，`gets` 同时给出值和一个 CAS 标记。CAS 常解释为 compare-and-swap，比较通过才替换。把标记当成服务发给你的一张凭据，原样传回，不要自己加一或猜具体数值。

## 刻意让另一笔写入插进来

```python
try:
    cache.set(key, b"2500", expire=30)
    refused = cache.cas(key, b"2350", old, expire=30)
    print(refused, cache.get(key))

    current, token = cache.gets(key)
    updated = str(int(current) + 50).encode()
    ok = cache.cas(key, updated, token, expire=30)
    print(ok, cache.get(key))
finally:
    cache.delete(key)
    cache.close()
```

运行 `python cas_price.py`。两次写入都由同一个程序依次发出，方便固定事件顺序。第一段已经保存旧标记。接下来假设另一位直接写 2500，缓存里现在有了新标记。

| 尝试 | 想写什么 | 传回哪次读的标记 | 返回值 | 实际保留 |
| --- | ---: | --- | --- | --- |
| 第一次 cas | 2350 | 读 2300 时 | False | 2500 |
| 第二次 cas | 2550 | 读 2500 时 | True | 2550 |

`str(int(current) + 50).encode()` 从里向外读，先把 `b"2500"` 转成数字，做加法得到 2550，转成文字，再编码成可发送的字节。第二次成功除了重新取标记，还必须重新算价格。若用新标记配旧数 2350，比较可能通过，业务仍会算错。

`finally` 只删除本次生成的随机键并关闭客户端。配套 atomic.py 将这里的过程和 Redis 的条件写入并排运行，需要两个服务都启动。做完在第一个终端停止这次实验。

## 三种失败需要分开

标记不一致说明手上的读数过时。键已过期或被驱逐时，客户端可能返回 None，需要回到权威来源。连接超时代表没有可靠收到响应，要按操作特性核对结果。不要在循环里用旧标记无限重试。Memcached 到期参数大于 30 天时会按 Unix 绝对时间解释，传长有效期要核对单位。

<details>
<summary>迁移练习　把乙的写入改为 0，甲仍希望在现价上加 50。应该输出什么？</summary>

第一次旧标记应被拒绝，缓存保留 `b"0"`。重新读取并计算，第二次变成 `b"50"`。不要写 `if int(current):` 判断价格有没有取到，零也是真实价格。先用 `current is None` 区分缺失。这里的 CAS 只能保护这一条缓存项，不能替代数据库里的价格变更事务。

</details>

[基本命令与 CAS](https://docs.memcached.org/protocols/basic/)　·　[pymemcache 客户端](https://pymemcache.readthedocs.io/en/latest/getting_started.html)

## 换个情况，自己判断

Memcached 中甲通过 gets 读到 2300 和版本标记。乙先改为 2500，甲再用旧标记 cas 写 2350 被拒绝。若要在最新值上加 50，应怎么办？

- **A**　只换新标记，继续提交原先算好的 2350
- **B**　用最新值和新标记尝试写 2550
- **C**　用普通 set 强制写回 2350

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 B。** 旧标记已不能证明数据没变。重读后要重新计算，若又有竞争还需处理下一次冲突。

**如果你选了 A**　新版本检查可以通过，但计算仍依据旧价，业务结果依旧错误。

**如果你选了 C**　这样会抹去乙刚才的更新，违背在最新价格上增加的要求。

</details>

---

**继续动手**　[在 Redis 与 Memcached 复现一次旧价格回填](../practice/01-cache/README.md)　·　[独立完成一道变式](../practice/01-cache/README.md#try-d0405)

**原始资料**　[docs.memcached.org · 1](https://docs.memcached.org/userguide/)　·　[docs.memcached.org · 2](https://docs.memcached.org/protocols/basic/)

[← Redis](redis.md)　·　[专题目录](README.md)　·　[搜索引擎 →](search-engine.md)
