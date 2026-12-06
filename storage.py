import json
from pathlib import Path
from models import Product, valid_text, valid_price, valid_quantity, Sale, Restock

DATA_FILE = Path(__file__).parent / "data" / "inventory.json"

def save_data(products, sales, path=DATA_FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"products": [vars(product) for product in products.values()], "sales": [dict(vars(transaction), kind=type(transaction).__name__) for transaction in sales]}
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, allow_nan=False)
    temporary.replace(path)

def load_data(path=DATA_FILE):
    path = Path(path)
    if not path.exists():
        return {}, []
    with path.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict) or not isinstance(data.get("products"), list) or not isinstance(data.get("sales"), list):
        raise ValueError("Invalid data structure")
    products = {}
    for row in data["products"]:
        if not isinstance(row, dict):
            raise ValueError("Invalid product row")
        product = Product(**row)
        if product.sku in products:
            raise ValueError("Duplicate SKU")
        products[product.sku] = product
    sales = []
    ids = set()
    for row in data["sales"]:
        if not isinstance(row, dict):
            raise ValueError("Invalid transaction row")
        row = row.copy()
        kind = row.pop("kind", "Sale")
        if kind == "Sale":
            transaction = Sale(**row)
        elif kind == "Restock":
            transaction = Restock(**row)
        else:
            raise ValueError("Unknown transaction type")
        if transaction.sku not in products or transaction.transaction_id in ids:
            raise ValueError("Invalid SKU or duplicate transaction ID")
        ids.add(transaction.transaction_id)
        sales.append(transaction)
    return products, sales
