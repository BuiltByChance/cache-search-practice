import json
import uuid
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:9201"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

alias = "catalog-" + uuid.uuid4().hex[:10]
old, new = alias + "-v1", alias + "-v2"

def create(index, exact):
    title = {"type":"text"}
    if exact:
        title["fields"] = {"raw":{"type":"keyword"}}
    request("PUT", "/" + index, {
        "settings": {"number_of_shards":1, "number_of_replicas":0},
        "mappings": {"properties":{"title":title, "price":{"type":"integer"}}}
    })

def find(index):
    query = {"bool":{"filter":[{"term":{"title.raw":"Blue Sea"}},
                               {"range":{"price":{"lte":2500}}}]}}
    result = request("POST", f"/{index}/_search", {"query":query})
    return [h["_id"] for h in result["hits"]["hits"]]

def switch(source, dest):
    request("POST", "/_aliases", {"actions":[
        {"remove":{"index":source, "alias":alias}},
        {"add":{"index":dest, "alias":alias}}
    ]})

create(old, False)
request("PUT", f"/{old}/_alias/{alias}")
for key, title, price in [("A","Blue Sea",2300),("B","Blue Deep Sea",2500)]:
    request("PUT", f"/{old}/_doc/{key}?refresh=wait_for", {"title":title, "price":price})
assert find(alias) == []
create(new, True)
copied = request("POST", "/_reindex?refresh=true", {
    "source":{"index":old}, "dest":{"index":new, "op_type":"create"}
})
assert copied["created"] == 2 and not copied["failures"]
assert find(new) == ["A"] and find(old) == []
switch(old, new)
assert find(alias) == ["A"]
print(alias, "new", find(alias))
switch(new, old)
assert find(alias) == []
print("rollback", find(alias))
switch(old, new)
assert find(alias) == ["A"] and list(request("GET","/_alias/"+alias)) == [new]
print("final", new, find(alias))
