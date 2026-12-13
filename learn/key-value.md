# 键值型存储，给一份价格取个能找回来的名字

[专题首页](../README.md)　·　[从头学](README.md)　·　[配套实作](../practice/01-cache/README.md)　·　[独立练习](../practice/01-cache/README.md#try-d0401)

**第一次读代码**　[基础课](basics/README.md)　·　[术语和符号](basics/symbols.md)　·　[Python 变量、缩进、列表、字典和循环](basics/python.md)　·　[Python 函数、导入、多个返回值和异常](basics/python-call.md)　·　[类、对象、虚拟环境和依赖安装](basics/python-env.md)　·　[表、行、键、查询和聚合](basics/sql.md)

页面想显示商品 17 的价格。每次请求你都知道商品编号，只需要快速拿到一个数字。先确定两个东西。用来查找的名字叫**键**，用这个名字取回的内容叫**值**。一个键对应一份当前值，换一个键就可能取回完全不同的内容。

## 先用 Python 字典练写、查、改、删

新建 `keys.py`，在文件所在目录运行 `python keys.py`。本例在进程内模拟读写，先不需要缓存服务器。

```python
items = {}
key = "product:17:price-cents:v1"
print(items.get(key))
items[key] = 2300
print(items[key])
items[key] = 2500
print(items)
old = items.pop(key)
print(old, items.get(key))
```

1. `{}` 创建空字典。`key` 保存一段文字，里面的冒号是普通字符，用来让人看出每段含义。计算机查找时比较完整的键。
2. `.get(key)` 在字典里查找，没找到就得到 None，表示没有这个值。直接写 `items[key]` 而键又不存在时会抛出 KeyError。
3. `items[key] = 2300` 存入整数分。再次用同一个键写 2500，输出字典里仍只有一项。之前的 2300 被替换。
4. `pop` 删除这一项并返回原来的值，最后一行看到 `2500 None`。再次调用不带默认值的 pop 会报 KeyError。

现在把第一次写入改成 0，再做一次。数字 0 是有效的免费商品价格，None 才表示没有查到。`if value:` 会把这两种都判为假。需要区分时写 `if value is not None:`。

## 找错键比完全找不到更难发现

商品 17 在东店卖 2300 分，西店卖 2500 分。两家店沿用同一个键，最后写入的店会覆盖另一家的价格。把下面内容追加到文件末尾。

```python
def price_key(shop, sku):
    return f"shop:{shop}:product:{sku}:price-cents:v1"

items[price_key("east", 17)] = 2300
items[price_key("west", 17)] = 2500
print(items[price_key("east", 17)])
print(items[price_key("west", 17)])
```

`def` 定义函数，shop 和 sku 是两个参数。带 f 的字符串把花括号内名字对应的值插入文字。第一次调用得到 `shop:east:product:17:price-cents:v1`。标明 cents 是提醒下一位读者数值以分为单位，v1 是我们约定的格式版本。它不会随价格更新自动增加。

## 放到共享服务以后

两个各自运行的 Python 程序通常有各自的字典。若它们需要共享这份结果，可以通过网络向 Redis、Memcached 等服务发读取或写入命令。这时除了命中和未命中，还会出现超时和连接失败。程序必须区分服务没回答与服务确认键不存在。还要了解这个产品能否保留数据、何时会移除已有键、能做哪些不可分割的修改。

<details>
<summary>迁移练习　同一店同一款商品显示的价格还取决于币种。输入中该怎么加？</summary>

让函数再接收 currency，键里加入 `:currency:{currency}:`。试着分别写入 CNY 和 USD，确认两次能独立读回。若会员身份也能改变最终价格，要么纳入相应维度，要么只缓存各人通用的基础价，在授权和价格规则校验后再计算个人价格。不要把令牌或敏感资料直接放入键名。

</details>

[Redis 键的命名与过期](https://redis.io/docs/latest/develop/using-commands/keyspace/)　·　[Python 字典](https://docs.python.org/3/tutorial/datastructures.html#dictionaries)

## 换个情况，自己判断

甲店和乙店都有 17 号商品，价格不同。两个程序都向同一存储里的 price:17 写价格。应该怎样给键取名？

- **A**　两个价格都存在 price:17，分两次读取就能依次拿到
- **B**　用金额当唯一的键，例如 price:2300
- **C**　每家店用独立键，例如 price:甲:17 和 price:乙:17

<details>
<summary>选好了，再看每种说法的理由</summary>

**选 C。** 例如 price:甲:17 和 price:乙:17。要独立查回两个价格，键里就要能区分这两个对象。

**如果你选了 A**　普通键值覆盖写只留下当前值。再次读取同一个键不会自动退回上一版本。

**如果你选了 B**　两家店可能有相同售价，而且查价前你往往还不知道金额。

</details>

---

**继续动手**　[在 Redis 与 Memcached 复现一次旧价格回填](../practice/01-cache/README.md)　·　[独立完成一道变式](../practice/01-cache/README.md#try-d0401)

**原始资料**　[redis.io](https://redis.io/docs/latest/develop/using-commands/keyspace/)　·　[docs.memcached.org](https://docs.memcached.org/)

[专题目录](README.md)　·　[缓存 →](caching.md)
