from storage import save_data, load_data
from models import valid_price, valid_text
from inventory import add_product, find_product, restock, record_sale, search_products, update_product
from reports import receipt, inventory_report, low_stock_report, sales_history


def read_price():
    price = input("Please enter the price: ").strip()
    pricedigit = ""
    if price.startswith("$"):
        price = price[1:]
    for char in price:
        if char in "0123456789.":
            pricedigit += char
        else:
            raise ValueError("Price must be a positive number, such as 2.50.")
    if pricedigit.count(".") > 1 or not pricedigit.replace(".", "").isdigit():
        raise ValueError("Enter a price such as 2.50.")
    if "." in pricedigit and len(pricedigit.split(".")[1]) > 2:
        raise ValueError("Price can have at most two decimal places.")
    price = float(pricedigit)
    if not valid_price(price):
        raise ValueError("Price must be positive and finite.")
    return price


def read_quantity(prompt, positive=False):
    quantity = input(prompt).strip()
    if not quantity.isascii() or not quantity.isdigit() or len(quantity) > 9:
        raise ValueError("Enter a whole number with up to 9 digits (no minus sign or decimal point).")
    quantity = int(quantity)
    if positive and quantity == 0:
        raise ValueError("Transaction quantity must be at least 1.")
    return quantity


def read_text(prompt, field):
    value = input(prompt).strip()
    if not valid_text(value):
        raise ValueError(f"{field} cannot be blank.")
    return value


def select_product(products):
    sku = read_text("Please enter the SKU: ", "SKU")
    product = find_product(products, sku)
    if product is None:
        raise ValueError(f"SKU {sku.upper()} not found. View inventory to find a valid SKU.")
    return product


def display_menu():
    print("\nINVENTORY SALES TRACKER\n1. Add product\n2. Restock\n3. Record sale\n4. Inventory\n5. Search\n6. Update\n7. Low stock\n8. Transaction history\n9. Save data\n10. Load data\n0. Quit")


def main():
    products = {}
    sales = []
    dirty = False
    load_failed = False
    try:
        products, sales = load_data()
    except (ValueError, TypeError) as error:
        print(f"Startup load failed: {error}. Starting with empty inventory; existing file has not been changed.")
        load_failed = True
    done = False
    while done == False:
        display_menu()
        choice = input("Choice: ").strip()
        try:
            if choice == "1":
                sku = read_text("Please enter the SKU: ", "SKU")
                if find_product(products, sku) is not None:
                    raise ValueError(f"SKU {sku.upper()} already exists. Use a unique SKU.")
                item = read_text("Please enter the item: ", "Product name")
                category = read_text("Please enter the category: ", "Category")
                price = read_price()
                quantity = read_quantity("Please enter the starting quantity: ")
                threshold = read_quantity("Please enter the low-stock threshold: ")
                if not add_product(products, sku, item, category, price, quantity, threshold):
                    raise ValueError("Product details rejected. No product added.")
                dirty = True
                print(f"Product {sku.upper()} added!")
            elif choice == "2":
                product = select_product(products)
                quantity = read_quantity("Please enter the number to restock: ", True)
                if not restock(product, quantity, sales):
                    raise ValueError("Restock rejected. Inventory unchanged.")
                dirty = True
                print(f"Restocked {product.item}. New quantity: {product.quantity}.")
            elif choice == "3":
                product = select_product(products)
                if not product.active:
                    raise ValueError(f"{product.item} is inactive. Activate it before selling.")
                quantity = read_quantity("Please enter the number you would like to buy: ", True)
                if quantity > product.quantity:
                    raise ValueError(f"Cannot sell {quantity} units: only {product.quantity} available. Enter a smaller quantity.")
                totalprice = record_sale(product, quantity, sales)
                if totalprice is None:
                    raise ValueError("Sale total is out of range. Inventory unchanged.")
                dirty = True
                receipt(product, quantity, totalprice)
                print(f"Remaining quantity: {product.quantity}")
            elif choice == "4":
                inventory_report(products.values())
            elif choice == "5":
                text = read_text("Please enter the item name: ", "Search text")
                matches = search_products(products, text)
                if matches:
                    inventory_report(matches)
                else:
                    print(f"No products match '{text}'. Try another name.")
            elif choice == "6":
                product = select_product(products)
                item = read_text("Please enter the item: ", "Product name")
                category = read_text("Please enter the category: ", "Category")
                price = read_price()
                threshold = read_quantity("Please enter the low-stock threshold: ")
                active = input("Active (y/n): ").strip().lower()
                if active not in ("y", "n"):
                    raise ValueError("Enter y for active or n for inactive.")
                if not update_product(product, item, category, price, threshold, active == "y"):
                    raise ValueError("Update rejected. Product unchanged.")
                dirty = True
                print(f"Product {product.sku} updated. Sales history preserved.")
            elif choice == "7":
                low_stock_report(products)
            elif choice == "8":
                sales_history(sales)
            elif choice == "9" or choice == "0":
                if choice == "0":
                    if not dirty:
                        done = True
                        continue
                    answer = input("Unsaved changes. Save before quitting? (y/n/c to cancel): ").strip().lower()
                    if answer == "n":
                        done = True
                        continue
                    if answer != "y":
                        print("Quit cancelled. Returning to menu.")
                        continue
                if load_failed:
                    answer = input("Startup file could not be read. Overwrite it? (y/n): ").strip().lower()
                    if answer != "y":
                        print("Save cancelled. Existing file unchanged.")
                        continue
                save_data(products, sales)
                dirty = False
                load_failed = False
                print("Data saved!")
                if choice == "0":
                    done = True
            elif choice == "10":
                if dirty and input("Discard unsaved changes and load? (y/n): ").strip().lower() != "y":
                    print("Load cancelled. Inventory unchanged.")
                    continue
                products, sales = load_data(allow_missing=False)
                dirty = False
                load_failed = False
                print("Data loaded!")
            else:
                print("Invalid menu choice. Enter a number from 0 to 10.")
        except ValueError as error:
            print(f"Action failed: {error}")
        except TypeError as error:
            print(f"Action failed: {error}")


if __name__ == "__main__":
    main()