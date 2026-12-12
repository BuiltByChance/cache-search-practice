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
