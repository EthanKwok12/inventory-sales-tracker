from models import Product, valid_text, Sale, Restock, Transaction

def find_product(products, sku):
    if valid_text(sku):
        return products.get(sku.strip().upper())
    else:
        return None

def add_product(products, sku, item, category, price, quantity, threshold, active=True):
    if not valid_text(sku) or find_product(products, sku) is not None:
        return False
    try:
        product = Product(sku, item, category, price, quantity, threshold, active)
    except ValueError:
        return False
    products[product.sku] = product
    return True

def next_id(sales):
    number = len(sales) + 1
    ids = []
    for transaction in sales:
        if not isinstance(transaction, Transaction):
            raise TypeError("Invalid transaction record.")
        ids.append(transaction.transaction_id)
    while str(number) in ids:
        number += 1
    return str(number)


def restock(product, quantity, sales=None):
    if not isinstance(product, Product):
        return False

    if sales is not None and not isinstance(sales, list):
        return False

    previous_quantity = product.quantity

    if not product.restock(quantity):
        return False

    if sales is not None:
        try:
            sales.append(Restock(product.sku, product.item,
                                 quantity, next_id(sales)))
        except (ValueError, TypeError):
            product.quantity = previous_quantity
            return False

    return True

def record_sale(product, quantity, sales):
    if not isinstance(product, Product):
        return None

    if product is None or not isinstance(sales, list):
        return None

    previous_quantity = product.quantity
    totalprice = product.sell(quantity)

    if totalprice is not None:
        try:
            transaction = Sale(product.sku, product.item,
                               quantity, product.price,
                               totalprice, next_id(sales))
            sales.append(transaction)
        except (ValueError, TypeError):
            product.quantity = previous_quantity
            return None

    return totalprice

def search_products(products, text):
    if not valid_text(text):
        return []
    matches = []
    for product in products.values():
        if not isinstance(product, Product):
            raise TypeError("Invalid product record.")

        if text.strip().lower() in product.item.lower():
            matches.append(product)
    return matches

def update_product(product, item, category, price, threshold, active):
    if not isinstance(product, Product):
        return False
    return product.update(item, category, price, threshold, active)