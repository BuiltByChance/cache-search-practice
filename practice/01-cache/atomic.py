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
