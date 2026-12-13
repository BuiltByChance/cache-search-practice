def apply(versions, cache, index, sku, version, price):
    if version <= versions.get(sku, 0):
        return False
    cache.pop(sku, None)
    if price is None:
        index.pop(sku, None)
    else:
        index[sku] = price
    versions[sku] = version
    return True
