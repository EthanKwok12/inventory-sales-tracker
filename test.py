from inventory import *

products = {}
sales = []
assert add_product(products, " p1 ", "Pencil", "Stationery", 1.25, 5, 2)
p = find_product(products, "P1")
assert record_sale(p, 2, sales) == 2.50 and p.quantity == 3
assert len(sales) == 1
before = sales.copy()
assert record_sale(p, 4, sales) is None and p.quantity == 3 and sales == before
assert not add_product(products, "p1", "Other", "A", 1, 1, 0)
assert not add_product(products, "P2", " ", "A", 1, 1, 0)
assert not add_product(products, "P2", "Other", "A", -1, 1, 0)
assert not restock(p, -1) and p.quantity == 3
assert search_products(products, " PEN ") == [p]
assert update_product(p, "New", "A", 2, 2, True) and sales == before
assert record_sale(p, 3, sales) == 6 and p.quantity == 0 and p.is_low_stock()
assert record_sale(None, 1, sales) is None
assert not restock(p, None)
print("12 assertion groups passed (including initial add).")

from tempfile import TemporaryDirectory
from pathlib import Path
from storage import save_data, load_data
with TemporaryDirectory() as folder:
    path = Path(folder) / "inventory.json"
    assert load_data(path) == ({}, [])
    save_data(products, sales, path)
    loaded, history = load_data(path)
    assert vars(loaded["P1"]) == vars(p) and [vars(t) for t in history] == [vars(t) for t in sales]
    path.write_text("{broken")
    try:
        load_data(path)
        assert False, "Malformed JSON accepted"
    except ValueError:
        pass
    assert p.quantity == 0
print("JSON round trip and malformed JSON checks passed.")
from models import Sale, Restock
from reports import sales_history
assert restock(p, 4, sales)
assert isinstance(sales[-1], Restock) and isinstance(sales[0], Sale)
assert "RESTOCK" in sales[-1].display() and "SALE" in sales[0].display()
sales_history(sales)
print("Transaction interface checks passed.")
from reports import recursive_total
assert recursive_total(sales) == sum(t.quantity for t in sales)
assert recursive_total([]) == 0
assert not add_product(products, "", "Item", "A", 1, 1, 0)
assert not restock(p, -1, sales)
with TemporaryDirectory() as folder:
    path = Path(folder) / "inventory.json"
    path.write_text('{"products": [null], "sales": []}')
    try:
        load_data(path)
        assert False, "Invalid row accepted"
    except ValueError:
        pass
print("Recursive total and reliability checks passed.")
from unittest.mock import patch
from io import StringIO
from contextlib import redirect_stdout
from main import main
with patch("main.load_data", return_value=({}, [])), patch("builtins.input", side_effect=["1", "P9", "Pen", "A", "$2", "5", "2", "2", "P9", "2", "3", "P9", "3", "4", "0", "n"]), redirect_stdout(StringIO()) as output:
    main()
assert "Qty: 4" in output.getvalue() and "$6.00" in output.getvalue()
print("Menu integration check passed.")
with TemporaryDirectory() as folder:
    path = Path(folder) / "inventory.json"
    with patch("main.load_data", side_effect=lambda: load_data(path)), patch("main.save_data", side_effect=lambda p, s: save_data(p, s, path)), patch("builtins.input", side_effect=["1", "P9", "Pen", "A", "2", "5", "2", "3", "P9", "2", "9", "0"]), redirect_stdout(StringIO()):
        main()
    with patch("main.load_data", side_effect=lambda: load_data(path)), patch("builtins.input", side_effect=["4", "8", "0"]), redirect_stdout(StringIO()) as output:
        main()
    assert "Qty: 3" in output.getvalue() and "$4.00" in output.getvalue()
print("Save, exit and restart integration check passed.")

# Regression checks for the final fixes.
from models import valid_price
from reports import low_stock_report, total_revenue, inventory_report
assert not valid_price(0.001) and not valid_price(float('inf'))
assert not valid_price(float('nan')) and valid_price(1.25)
assert search_products(products, '   ') == []
assert total_revenue(sales) == 8.50
with redirect_stdout(StringIO()) as output:
    low_stock_report({})
assert 'No low-stock products.' in output.getvalue()
with TemporaryDirectory() as folder:
    path = Path(folder) / 'inventory.json'
    with patch('main.load_data', side_effect=lambda allow_missing=True: load_data(path, allow_missing)), patch('builtins.input', side_effect=['1','P9','Pen','A','2','5','2','10','y','4','0','n']), redirect_stdout(StringIO()) as output:
        main()
    assert 'No saved inventory exists' in output.getvalue()
    assert 'Qty: 5' in output.getvalue()
    with patch('main.load_data', return_value=({}, [])), patch('main.save_data', side_effect=lambda p,s: save_data(p,s,path)), patch('builtins.input', side_effect=['1','P9','Pen','A','2','5','2','0','y']), redirect_stdout(StringIO()) as output:
        main()
    assert load_data(path)[0]['P9'].quantity == 5
print('Final regression checks passed.')

# Week 8 acceptance check: five products, three sales, search, update and reports.
products = {}
sales = []
for i in range(5):
    assert add_product(products, f'P{i}', f'Pen {i}', 'Stationery', 2, 10, 2)
for i in range(3):
    assert record_sale(products[f'P{i}'], 2, sales) == 4
assert len(search_products(products, 'pen')) == 5
assert update_product(products['P0'], 'New pen', 'Stationery', 3, 2, True)
assert len(sales) == 3 and total_revenue(sales) == 12
with redirect_stdout(StringIO()) as output:
    inventory_report(products.values())
    sales_history(sales)
assert 'P4' in output.getvalue() and '$12.00' in output.getvalue()
print('Five-product, three-sale acceptance check passed.')

# Extra checks for restricted exception handling.
assert not valid_price(10**400)
assert not add_product(products, "BIG", "Pen", "A", 1, 10**400, 2)
assert not restock(products["P0"], 10**400, sales)
with TemporaryDirectory() as folder:
    path = Path(folder) / "missing.json"
    try:
        load_data(path, allow_missing=False)
    except ValueError as error:
        assert "No saved inventory exists" in str(error)
    else:
        assert False, "Missing file should be rejected"
print("Restricted exception handling checks passed.")