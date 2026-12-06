from datetime import datetime

# Product objects replace the earlier product lists.

def valid_text(value):
    return isinstance(value, str) and value.strip() != ""

def valid_price(price):
    return type(price) in (int, float) and 0 < price <= 999999999 and round(price, 2) == price

def valid_stock(quantity):
    return type(quantity) is int and 0 <= quantity <= 999999999

def valid_quantity(quantity):
    return type(quantity) is int and 0 < quantity <= 999999999

def product_error(item, category, price, threshold, active):
    if not valid_text(item):
        return "Product name cannot be blank."
    if not valid_text(category):
        return "Category cannot be blank."
    if not valid_price(price):
        return "Price must be positive and have at most two decimal places."
    if not valid_stock(threshold):
        return "Low-stock threshold must be a nonnegative whole number."
    if type(active) is not bool:
        return "Active status must be True or False."
    return ""

class Product:
    def __init__(self, sku, item, category, price, quantity, threshold, active=True):
        if not valid_text(sku):
            raise ValueError("SKU cannot be blank.")
        if not valid_stock(quantity):
            raise ValueError("Starting quantity must be a nonnegative whole number.")
        self.sku = sku.strip().upper()
        self.quantity = quantity
        if not self.update(item, category, price, threshold, active):
            raise ValueError(product_error(item, category, price, threshold, active))

    def update(self, item, category, price, threshold, active):
        if not valid_text(item) or not valid_text(category):
            return False
        if not valid_price(price) or not valid_stock(threshold) or type(active) is not bool:
            return False
        self.item = item.strip()
        self.category = category.strip()
        self.price = price
        self.threshold = threshold
        self.active = active
        return True

    def restock(self, quantity):
        if not valid_quantity(quantity) or not valid_stock(self.quantity + quantity):
            return False
        self.quantity += quantity
        return True

    def sell(self, quantity):
        if not self.active or not valid_quantity(quantity) or quantity > self.quantity:
            return None
        price = self.price
        totalprice = float(price) * int(quantity)
        if not 0 < totalprice <= 999999999999999999:
            return None
        self.quantity -= quantity
        return round(totalprice, 2)

    def is_low_stock(self):
        return self.active and self.quantity <= self.threshold


class Transaction:
    def __init__(self, sku, item, quantity, transaction_id=None, timestamp=None):
        if not valid_text(sku) or not valid_text(item) or not valid_quantity(quantity):
            raise ValueError("Invalid transaction")
        if transaction_id is not None and not valid_text(transaction_id):
            raise ValueError("Invalid transaction ID")
        if timestamp is not None:
            if not valid_text(timestamp):
                raise ValueError("Invalid timestamp")
            datetime.fromisoformat(timestamp)
        self.sku = sku
        self.item = item
        self.quantity = quantity
        self.transaction_id = transaction_id
        if timestamp is None:
            self.timestamp = datetime.now().isoformat(timespec="seconds")
        else:
            self.timestamp = timestamp

    def display(self):
        raise ValueError("Use a Sale or Restock transaction.")

class Sale(Transaction):
    def __init__(self, sku, item, quantity, price, totalprice, transaction_id=None, timestamp=None):
        super().__init__(sku, item, quantity, transaction_id, timestamp)
        if not valid_price(price) or type(totalprice) not in (int, float) or not 0 < totalprice <= 999999999999999999 or round(float(price) * int(quantity), 2) != totalprice:
            raise ValueError("Invalid sale total")
        self.price = price
        self.totalprice = totalprice

    def display(self):
        return f"{self.timestamp} | SALE {self.sku} | {self.item} | {self.quantity} x ${self.price:.2f} | ${self.totalprice:.2f}"

class Restock(Transaction):
    def display(self):
        return f"{self.timestamp} | RESTOCK {self.sku} | {self.item} | +{self.quantity}"
