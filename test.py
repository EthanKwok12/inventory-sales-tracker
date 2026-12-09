from inventory import add_product, find_product, restock, record_sale, search_products, update_product, next_id
from models import Product, Sale, Restock, valid_price, Transaction
from reports import recursive_total, total_revenue
from storage import save_data, load_data
from pathlib import Path
from tempfile import TemporaryDirectory


def main():
    products = {}
    sales = []
    assert add_product(products, " p1 ", "Pencil", "Stationery", 1.25, 5, 2)
    product = find_product(products, "P1")
    assert record_sale(product, 2, sales) == 2.50
    assert product.quantity == 3
    assert len(sales) == 1
    assert record_sale(product, 4, sales) is None
    assert product.quantity == 3 and len(sales) == 1
    assert not add_product(products, "p1", "Pen", "A", 1, 1, 0)
    assert not add_product(products, "P2", " ", "A", 1, 1, 0)
    assert not valid_price(-1)
    assert not valid_price(0.001)
    assert not valid_price(float("inf"))
    assert not restock(product, -1, sales)
    assert product.quantity == 3 and len(sales) == 1
    assert search_products(products, " PEN ") == [product]
    assert search_products(products, " ") == []
    assert update_product(product, "New pencil", "A", 2, 2, True)
    assert sales[0].item == "Pencil" and sales[0].price == 1.25
    assert record_sale(product, 3, sales) == 6
    assert product.quantity == 0 and product.is_low_stock()
    assert restock(product, 4, sales)
    assert isinstance(sales[0], Sale) and isinstance(sales[-1], Restock)
    assert sales[0].transaction_id != sales[-1].transaction_id
    assert total_revenue(sales) == 8.50
    total = 0
    for transaction in sales:
        total += transaction.quantity
    assert recursive_total(sales) == total
    assert recursive_total([]) == 0
    print("Product, transaction, search and recursion tests passed.")

    with TemporaryDirectory() as folder:
        path = Path(folder) / "inventory.json"
        assert load_data(path) == ({}, [])
        save_data(products, sales, path)
        loaded, history = load_data(path)
        assert loaded["P1"].quantity == product.quantity
        assert total_revenue(history) == total_revenue(sales)
        for i in range(len(sales)):
            assert history[i].display() == sales[i].display()
            assert history[i].transaction_id == sales[i].transaction_id
        for bad_data in ['{broken', '{"products": [null], "sales": []}']:
            path.write_text(bad_data)
            rejected = False
            try:
                load_data(path)
            except ValueError:
                rejected = True
            except TypeError:
                rejected = True
            assert rejected
            assert product.quantity == 4
        missing = Path(folder) / "missing.json"
        rejected = False
        try:
            load_data(missing, False)
        except ValueError:
            rejected = True
        assert rejected
    print("Storage tests passed.")

    products = {}
    sales = []
    for i in range(5):
        assert add_product(products, f"P{i}", f"Pen {i}", "Stationery", 2, 10, 2)
    for i in range(3):
        assert record_sale(products[f"P{i}"], 2, sales) == 4
    assert len(search_products(products, "pen")) == 5
    assert update_product(products["P0"], "New pen", "Stationery", 3, 2, True)
    assert len(sales) == 3 and total_revenue(sales) == 12
    product = Product("P001", "Pencil", "Stationery", 1.25, 10, 5, True)

    sales = ()  # Invalid transaction collection

    assert restock(product, 5, sales) == False
    assert product.quantity == 10
    product = Product("P001", "Pencil", "Stationery", 1.25, 10, 5, True)
    sales = ()

    assert record_sale(product, 5, sales) is None
    assert product.quantity == 10

    sales = ["invalid transaction"]

    try:
        next_id(sales)
        assert False
    except TypeError:
        pass

    product = "Pencil"
    sales = []

    assert restock(product, 5, sales) == False
    assert record_sale(product, 5, sales) is None
    product = "Pencil"

    assert update_product(product, "Pen", "Stationery",
                          2.50, 5, True) == False




    print("Five-product and three-sale test passed.")
    print("All tests passed.")



if __name__ == "__main__":
    main()