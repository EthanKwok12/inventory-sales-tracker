**Inventory Sales Tracker**
A Python command-line application for managing products, inventory, sales and restocks in a small retail store.

**Running the program**
Clone the repository and run python main.py.
Run python test_inventory.py to test the program.

**Menu**
1. Add product
2. Restock
3. Record sale
4. Inventory
5. Search
6. Update product
7. Low stock
8. Transaction history
9. Save data
10. Load data
0. Quit

**Product fields and sample records**
SKU, name, category, unit price, quantity, low-stock threshold, active status.
- P001, Pencil, Stationery, $1.25, 20, 5, True
- P002, Notebook, Stationery, $3.50, 12, 3, True
- P003, Eraser, Stationery, $0.75, 8, 2, True

SKUs must be unique. Text fields cannot be blank. Prices must be positive, stock cannot be negative, and transaction quantities must be positive. Sales cannot exceed available stock. Rejected transactions leave stock unchanged.
State trace
P001 starts with 20 units. Restocking 5 gives 25. Selling 4 leaves 21. Subtotal: 4 x $1.25 = $5.00.

Expected inventory line:
P001 | Pencil | Stationery | $1.25 | Qty: 21 | Low: 5 | Active: True

Expected receipt line:
SALE P001 | 4 x $1.25 | $5.00

**Workflow pseudocode**
Add product: Read fields, validate fields and SKU, store product.

Restock: Find product, validate quantity, increase stock, record transaction.

Record sale: Find product, validate quantity and availability, calculate subtotal, reduce stock, record sale.

Inventory report: Loop through products and display each record.

Implementation order: validation, product lookup, add, restock, sale, reports. Test each before integrating the menu.

**Modules**
- main.py: Menu and input handling
- models.py: Product and transaction classes
- inventory.py: Product and transaction functions
- reports.py: Reports and recursive totals
- storage.py: Save and load functions
- test_inventory.py: Automated assertions

Product class 
------------------------------
sku, item, category, price
quantity, threshold, active
------------------------------
update(), restock(), sell()
is_low_stock()

Transaction is the base class of Sale and Restock. Both implement display().

**Storage**

Data is saved in data/inventory.json. The JSON contains products and sales lists. Products store their seven fields. Transactions store kind, SKU, item, quantity, transaction ID and timestamp; sales also store price and totalprice. Invalid JSON is rejected without replacing current inventory.

Tests
| Test | Expected result | Actual result |
| --- | --- | --- |
| Valid sale | stock 5 to 3, subtotal $2.50 | Matches |
| Oversell | stock and history unchanged | Matches |
| Duplicate SKU | rejected | Rejected |
| Blank name | rejected | Rejected |
| Invalid price | rejected | Rejected |
| Negative restock | rejected | Rejected |
| Sell remaining stock | stock 0, low stock true | Matches |
| Search and update | match found, historical sale unchanged | Matches |
| JSON save and load | inventory and revenue restored | Matches |
| Malformed JSON and invalid rows | rejected | Rejected |
| Recursive total | equals loop total | Matches |
| Five products and three sales | revenue $12.00 | Matches |
