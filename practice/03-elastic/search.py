import json
import uuid
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:9200"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

index = "books-" + uuid.uuid4().hex[:10]
fields = {"title": {"type": "text", "analyzer": "standard"},
          "sku": {"type": "keyword"}, "price": {"type": "integer"}}
request("PUT", "/" + index, {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {"dynamic": "strict", "properties": fields}
})

def ids(q):
    obj = request("POST", f"/{index}/_search", {"query": q, "_source": False})
    return sorted(h["_id"] for h in obj["hits"]["hits"])

def save(sku, title, price):
    request("PUT", f"/{index}/_doc/{sku}?refresh=wait_for",
            {"sku": sku, "title": title, "price": price})

analysis = request("POST", f"/{index}/_analyze", {"field":"title", "text":"Blue Sea"})
print(index, [(t["token"], t["position"]) for t in analysis["tokens"]])
save("A", "Blue Sea", 2300)
save("B", "Blue Deep Sea", 2500)
save("C", "Red Sea", 2700)

both = {"match": {"title": {"query":"BLUE Sea", "operator":"and"}}}
phrase = {"match_phrase": {"title":"blue sea"}}
cheap = {"bool": {"must":[both], "filter":[{"range":{"price":{"lt":2500}}}]}}
assert ids(both) == ["A","B"] and ids(phrase) == ["A"] and ids(cheap) == ["A"]
assert ids({"term":{"title":"Blue"}}) == []
assert ids({"term":{"sku":"A"}}) == ["A"]
print("AND", ids(both), "phrase", ids(phrase), "cheap", ids(cheap))

save("A", "Blue Sea", 2700)
request("DELETE", f"/{index}/_doc/B?refresh=wait_for")
print("after price and deletion", ids(both), ids(cheap))
assert ids(cheap) == [] and ids(both) == ["A"]
