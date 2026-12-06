import json
from pathlib import Path
from models import Product, Sale, Restock

DATA_FILE = Path(__file__).parent / "data" / "inventory.json"

def save_data(products, sales, path=DATA_FILE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {"products": [vars(product) for product in products.values()], "sales": [dict(vars(transaction), kind=type(transaction).__name__) for transaction in sales]}
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, allow_nan=False)
    temporary.replace(path)

def load_data(path=DATA_FILE, allow_missing=True):
    path = Path(path)
    if not path.exists():
        if allow_missing:
            return {}, []
        raise FileNotFoundError("No saved inventory exists. Save data first.")
    with path.open(encoding="utf-8") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as error:
            raise ValueError(f"Invalid JSON at line {error.lineno}, column {error.colno}.") from error
    if not isinstance(data, dict) or not isinstance(data.get("products"), list) or not isinstance(data.get("sales"), list):
        raise ValueError("Saved data must contain products and sales lists.")
    products = {}
    for index, row in enumerate(data["products"], 1):
        if not isinstance(row, dict):
            raise ValueError(f"Product row {index} must be an object.")
        try:
            product = Product(**row)
        except (ValueError, TypeError, OverflowError) as error:
            raise ValueError(f"Product row {index}: {error}") from error
        if product.sku in products:
            raise ValueError(f"Product row {index}: duplicate SKU {product.sku}.")
        products[product.sku] = product
    sales = []
    ids = set()
    for row in data["sales"]:
        if not isinstance(row, dict):
            raise ValueError(f"Transaction row {len(sales) + 1} must be an object.")
        row = row.copy()
        kind = row.pop("kind", "Sale")
        try:
            if kind == "Sale":
                transaction = Sale(**row)
            elif kind == "Restock":
                transaction = Restock(**row)
            else:
                raise ValueError("Unknown transaction type")
        except (ValueError, TypeError, OverflowError) as error:
            raise ValueError(f"Transaction row {len(sales) + 1}: {error}") from error
        if transaction.sku not in products:
            raise ValueError(f"Transaction references unknown SKU {transaction.sku}.")
        if transaction.transaction_id in ids:
            raise ValueError(f"Duplicate transaction ID: {transaction.transaction_id}.")
        ids.add(transaction.transaction_id)
        sales.append(transaction)
    return products, sales
