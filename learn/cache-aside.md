# 旁路缓存，为什么数据库改完、缓存也删了，还是能看到旧价格

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-cache/README.md)　·　[独立练习](../practice/01-cache/README.md#try-d0403)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

**需要时回看**　[缓存](caching.md)

详情页先查缓存，找不到时由应用去数据库取值，再填回缓存。改价时应用先提交数据库，再让相应的缓存键失效。这种由应用安排两边调用的读写方式叫 Cache-Aside，中文常叫旁路缓存。关键在于数据库和缓存是两个各自运行的系统，操作之间会夹进其他请求。

## 第一步，先写一个能跑的正常版本

使用 Python 3 新建 `aside.py`，在同目录运行 `python aside.py`。SQLite 是 Python 自带的数据库，`:memory:` 让它只在本次程序运行期间保存数据。字典在这个实验中充当缓存。

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE product(id INTEGER PRIMARY KEY, price INTEGER)")
db.execute("INSERT INTO product VALUES(17,2300)")
db.commit()
cache = {}

def load():
    print("read database")
    return db.execute("SELECT price FROM product WHERE id=17").fetchone()[0]

def price():
    hit = cache.get(17)
    if hit is not None:
        return hit
    value = load()
    cache[17] = value
    return value

def change(value):
    with db:
        db.execute("UPDATE product SET price=? WHERE id=17", (value,))
    cache.pop(17, None)

print(price())
print(price())
change(2500)
print(price())
```

- `load` 只做一次数据库读取。`fetchone()` 拿一行，这里保证 17 存在，所以 `[0]` 可以取第一列。真实接口还要处理商品不存在。
- `price` 先读缓存，命中就 return。未命中才运行 load、写缓存、返回，这是读取的三个动作。
- `change` 只改数据库，问号由驱动用参数替换。`(value,)` 末尾的逗号说明这是一个只有一项的元组。退出 `with db:` 时成功则提交，异常则回滚。删缓存的一行已经退回上一层缩进，所以正常路径是先提交，再删键。
- 输出的价格依次为 2300、2300、2500。数一下 `read database` 只出现两次。第二次读取在 if 里提前返回。

## 第二步，亲手暂停一次读取

把下面几行接在同一文件末尾。这里故意把一次未命中的取数和回填拆开，让另一次操作刚好夹在中间。程序按顺序执行，所以每次都能重现，不需要会写线程。

```python
cache.pop(17, None)
delayed = load()
change(2700)
cache[17] = delayed
print("screen", price(), "database", load())
cache.pop(17, None)
print("after removal", price())
db.close()
```

| 操作 | 数据库 | 缓存 | 慢请求手上的值 |
| --- | ---: | --- | --- |
| 甲刚从库里取完 | 2500 | 无 | 2500 |
| 乙改价并提交、删键 | 2700 | 无 | 2500 |
| 甲终于把结果填回 | 2700 | 2500 | 2500 |
| 丙打开详情页 | 2700 | 命中 2500 | 已结束 |

于是屏幕显示 2500，数据库却是 2700。最后主动删除一次，才读回 2700。配套 price.py 用真实 Redis 和 Memcached 给旧值设 2 秒有效期，等待它确实失效后再读。注意这 2 秒从甲完成回填时算，不能承诺「乙提交后一定最多旧 2 秒」。

## 第三步，按需求选择补救

商品浏览允许短时间旧价，可以组合有限 TTL、提交后失效、可靠重试失效步骤和监控。要求刚改过价的运营人员立即看到最新版本，可以让请求携带最低版本，缓存记录低于它时绕过缓存。若要拒绝旧回填，还需原子地比较版本，并考虑键被删除后在哪里保留版本依据。真正结算按权威记录核价，在事务里确认订单条款。

还有一类错误与时序无关。缓存服务连接失败时，`get` 可能抛出异常。要给操作设置超时，根据错误类型决定是否限流回源，避免一个缓存故障把全部请求同时转给数据库。

<details>
<summary>自己验证　让合法价格为零。再把命中判断改成 if hit，价格和查询次数各会怎样？</summary>

在 db.close() 前加入 `change(0)`、`print(price())`、`print(price())`。用 `is not None` 时只新增一次数据库查询。改成 `if hit:` 后两次都会查库，因为零在条件中被看作假。页面两次都能显示 0，只看结果发现不了这项性能错误。

</details>

[微软架构指南中的 Cache-Aside](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)　·　[Redis 旁路缓存示例](https://redis.io/docs/latest/develop/use-cases/cache-aside/)

## 换个情况，自己判断

读者甲缓存未命中，查到旧价后暂停。乙提交新价并删缓存。随后甲把刚才查的旧价写回。下一位读者可能看见什么？

- **A**　旧价，因为删除发生在旧结果写回之前
- **B**　始终查不到价格，因为删过的键永久不能再建
- **C**　必定是新价，因为数据库已经提交

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 A。** 按实际发生顺序排列，最后一次修改缓存的是甲。可考虑版本判断、协调填充和限制过期时间等办法。

**如果你选了 B**　删除只清掉当时的值。之后的写操作仍可创建相同的键。

**如果你选了 C**　下一位读者可能直接命中缓存，不会重新读取数据库。

</details>

---

**继续动手**　[在 Redis 与 Memcached 复现一次旧价格回填](../practice/01-cache/README.md)　·　[独立完成一道变式](../practice/01-cache/README.md#try-d0403)

**原始资料**　[Microsoft Learn](https://learn.microsoft.com/en-us/azure/architecture/patterns/cache-aside)

[← 缓存](caching.md)　·　[专题目录](README.md)　·　[Redis →](redis.md)
