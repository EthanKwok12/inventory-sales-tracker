from models import Sale, Transaction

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

def transaction_time(transaction):
    return transaction.timestamp


def sales_history(sales):
    for transaction in sales:
        if not isinstance(transaction, Transaction):
            raise TypeError("Invalid transaction record.")
    if not sales:
        print("No transactions yet.")
    for transaction in sorted(sales, key=transaction_time):
        print(transaction.display())
    total = 0
    for transaction in sales:
        total += transaction.quantity
    print(f"Total units moved: {total}")
    print(f"Total sales revenue: ${total_revenue(sales):.2f}")

def recursive_total(sales):
    # Base case
    if sales == []:
        return 0
    # Recursive case
    return sales[0].quantity + recursive_total(sales[1:])
