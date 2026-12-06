from models import Sale

def receipt(product, quantity, totalprice):
    item = product.item
    print(f"Your price for your {item}s is: ${totalprice:.2f}!")
    print(f"SALE {product.sku} | {quantity} x ${product.price:.2f} | ${totalprice:.2f}")

def inventory_report(products):
    products = list(products)
    if not products:
        print("No products found.")
    for product in products:
        print(f"{product.sku} | {product.item} | {product.category} | ${product.price:.2f} | Qty: {product.quantity} | Low: {product.threshold} | Active: {product.active}")

def low_stock_report(products):
    low_stock = []
    for product in products.values():
        if product.is_low_stock():
            low_stock.append(product)
    if low_stock:
        inventory_report(low_stock)
    else:
        print("No low-stock products.")

def total_revenue(sales):
    totalprice = 0
    for transaction in sales:
        if isinstance(transaction, Sale):
            totalprice += transaction.totalprice
    return round(totalprice, 2)

def sales_history(sales):
    if not sales:
        print("No transactions yet.")
    for transaction in sorted(sales, key=lambda transaction: transaction.timestamp):
        print(transaction.display())
    print(f"Total units moved: {recursive_total(sales)}")
    print(f"Total sales revenue: ${total_revenue(sales):.2f}")

def recursive_total(sales, start=0, end=None):
    if end is None:
        end = len(sales)
    # Base case: empty range contributes zero; one record contributes its quantity.
    if start == end:
        return 0
    if end - start == 1:
        return sales[start].quantity
    # Recursive case: split the range and add the totals.
    middle = (start + end) // 2
    return recursive_total(sales, start, middle) + recursive_total(sales, middle, end)
