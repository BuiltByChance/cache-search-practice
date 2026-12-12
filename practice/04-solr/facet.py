import json
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError

base = "http://127.0.0.1:8983/solr/booklab"

def request(method, path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = Request(base + path, data=data, method=method,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=30) as res:
            return json.load(res)
    except HTTPError as error:
        raise RuntimeError((method, path, error.code, error.read().decode()[:600])) from error

for name, kind in [("label_book","text_general"),("shelf_book","string"),("cents_book","pint")]:
    request("POST", "/schema", {"add-field":{
        "name":name, "type":kind, "stored":True, "indexed":True, "multiValued":False
    }})

def item(key, title, area, price):
    return dict(id=key, label_book=title, shelf_book=area, cents_book=price)

def page():
    params = urlencode({"q":"label_book:sea", "fq":"cents_book:[* TO 2500]",
                        "fl":"id,cents_book", "sort":"cents_book asc,id asc",
                        "facet":"true","facet.field":"shelf_book","facet.mincount":"1",
                        "wt":"json","json.nl":"map"})
    result = request("GET", "/select?" + params)
    ids = [r["id"] for r in result["response"]["docs"]]
    buckets = result["facet_counts"]["facet_fields"]["shelf_book"]
    print(ids, buckets)
    return ids, buckets

request("POST", "/update?commit=true", [
    item("A","Blue Sea","travel",2300), item("B","Blue Deep Sea","nature",2500),
    item("C","Red Sea","travel",2700)])
assert page() == (["A","B"], {"travel":1, "nature":1})
request("POST", "/update?commit=true", [item("A","Blue Sea","travel",2800)])
assert page() == (["B"], {"nature":1})
request("POST", "/update?commit=true", {"delete":{"id":"B"}})
assert page() == ([], {})
