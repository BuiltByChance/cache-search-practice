import re
from collections import defaultdict

def tokens(s):
    return re.findall("[a-z0-9]+", s.lower())  # 仅面向本题的英文样本

docs = {"A": "Blue Sea", "B": "Blue Deep Sea", "C": "Red Sea"}
postings = defaultdict(lambda: defaultdict(list))
for doc, title in docs.items():
    for pos, word in enumerate(tokens(title)):
        postings[word][doc].append(pos)

def phrase(a, b):
    same = postings[a].keys() & postings[b].keys()
    return sorted(d for d in same
                  if any(pos + 1 in postings[b][d] for pos in postings[a][d]))

both = sorted(postings["blue"].keys() & postings["sea"].keys())
together = phrase("blue", "sea")
print("sea", dict(postings["sea"]), "AND", both, "phrase", together)
assert both == ["A", "B"] and together == ["A"]
assert phrase("sea", "blue") == []
