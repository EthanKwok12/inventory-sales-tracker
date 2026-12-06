def valid_text(value):
    return isinstance(value, str) and value.strip() != ""

def valid_price(price):
    return type(price) in (int, float) and 0 < price < float("inf")

def valid_stock(quantity):
    return type(quantity) is int and quantity >= 0

def valid_quantity(quantity):
    return type(quantity) is int and quantity > 0

def find_product(products, sku):
    for product in products:
        if product[0] == sku:
            return product
    return None

def add_product(products, sku, item, category, price, quantity, threshold, active=True):
    if not valid_text(sku) or not valid_text(item) or not valid_text(category):
        return False
    if not valid_price(price) or not valid_stock(quantity) or not valid_stock(threshold) or type(active) is not bool:
        return False
    if find_product(products, sku) is not None:
        return False
    products.append([sku, item, category, price, quantity, threshold, active])
    return True

def restock(product, quantity):
    if product is None or not valid_quantity(quantity):
        return False
    product[4] += quantity
    return True

def record_sale(product, quantity):
    if product is None or not product[6] or not valid_quantity(quantity) or quantity > product[4]:
        return None
    price = product[3]
    totalprice = float(price) * int(quantity)
    product[4] -= quantity
    return totalprice

def receipt(product, quantity, totalprice):
    item = product[1]
    print(f"Your price for your {item}s is: ${totalprice:.2f}!")
    print(f"SALE {product[0]} | {quantity} x ${product[3]:.2f} | ${totalprice:.2f}")

if __name__ == "__main__":
    products = []
    assert add_product(products, "P001", "Pencil", "Stationery", 1.25, 20, 5)
    product = find_product(products, "P001")
    assert restock(product, 5)
    totalprice = record_sale(product, 4)
    assert totalprice == 5 and product[4] == 21
    receipt(product, 4, totalprice)
    assert not add_product(products, "P001", "Duplicate", "Stationery", 1, 1, 0)
    assert not add_product(products, "P002", "", "Stationery", 1, 1, 0)
    assert record_sale(product, 22) is None and product[4] == 21
    print("Four validation tests passed.")
