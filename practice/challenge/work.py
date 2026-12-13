def apply(versions, cache, index, sku, version, price):
    if version <= versions.get(sku, 0):
        return False
    if price:
        index[sku] = price
        versions[sku] = version
    else:
        index.pop(sku, None)
        versions.pop(sku, None)
    return True
