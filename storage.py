import json
from pathlib import Path
from models import Product, Sale, Restock

DATA_FILE = Path(__file__).parent / "data" / "inventory.json"


def save_data(products, sales, path=DATA_FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    product_rows = []
    for product in products.values():
        product_rows.append({"sku": product.sku, "item": product.item,
                             "category": product.category, "price": product.price,
                             "quantity": product.quantity, "threshold": product.threshold,
                             "active": product.active})
    sale_rows = []
    for transaction in sales:
        row = {"sku": transaction.sku, "item": transaction.item,
               "quantity": transaction.quantity, "transaction_id": transaction.transaction_id,
               "timestamp": transaction.timestamp}
        if isinstance(transaction, Sale):
            row["kind"] = "Sale"
            row["price"] = transaction.price
            row["totalprice"] = transaction.totalprice
        else:
            row["kind"] = "Restock"
        sale_rows.append(row)
    data = {"products": product_rows, "sales": sale_rows}
    # Write to a temporary file first to protect the previous save.
    temporary = path.with_suffix(".tmp")
    with open(temporary, "w", encoding="utf_8") as f:
        json.dump(data, f, indent=2, allow_nan=False)
    temporary.replace(path)


def check_row(row, keys):
    if not isinstance(row, dict):
        raise TypeError("Record must be a dictionary.")
    for key in keys:
        if key not in row:
            raise ValueError(f"Record is missing {key}.")


def load_data(path=DATA_FILE, allow_missing=True):
    path = Path(path)
    if not path.is_file():
        if allow_missing:
            return {}, []
        raise ValueError("No saved inventory exists. Save data first.")
    with open(path, "r", encoding="utf_8") as f:
        try:
            data = json.load(f)
        except ValueError as error:
            raise ValueError(f"Invalid JSON: {error}")
    check_row(data, ["products", "sales"])
    if not isinstance(data["products"], list) or not isinstance(data["sales"], list):
        raise TypeError("Products and sales must be lists.")
    products = {}
    for row in data["products"]:
        check_row(row, ["sku", "item", "category", "price", "quantity", "threshold", "active"])
        product = Product(row["sku"], row["item"], row["category"], row["price"],
                          row["quantity"], row["threshold"], row["active"])
        if product.sku in products:
            raise ValueError(f"Duplicate SKU: {product.sku}.")
        products[product.sku] = product
    sales = []
    ids = []
    for row in data["sales"]:
        check_row(row, ["sku", "item", "quantity", "transaction_id", "timestamp"])
        if row["transaction_id"] is None or row["timestamp"] is None:
            raise ValueError("Transaction ID and timestamp cannot be missing.")
        kind = row.get("kind", "Sale")
        if kind == "Sale":
            check_row(row, ["price", "totalprice"])
            transaction = Sale(row["sku"], row["item"], row["quantity"], row["price"],
                               row["totalprice"], row["transaction_id"], row["timestamp"])
        elif kind == "Restock":
            transaction = Restock(row["sku"], row["item"], row["quantity"],
                                  row["transaction_id"], row["timestamp"])
        else:
            raise ValueError("Unknown transaction type.")
        if transaction.sku not in products:
            raise ValueError(f"Unknown transaction SKU: {transaction.sku}.")
        if transaction.transaction_id in ids:
            raise ValueError("Duplicate transaction ID.")
        ids.append(transaction.transaction_id)
        sales.append(transaction)
    return products, sales
