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

else:
    print("Please enter a valid quantity!")