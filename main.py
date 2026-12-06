from storage import save_data, load_data
from models import valid_price
from inventory import add_product, find_product, restock, record_sale, search_products, update_product
from reports import receipt, inventory_report, low_stock_report, sales_history

def read_price():
    price = input("Please enter the price: ").strip()
    pricedigit = ""
    for char in price:
        if char in "0123456789" or char == ".":
            pricedigit = pricedigit + char
        elif char != "$" or pricedigit != "" or price.count("$") != 1:
            print("Please enter a valid price!")
            return None
    if pricedigit.count(".") > 1 or not pricedigit.replace(".", "").isdigit():
        print("Please enter a valid price!")
        return None
    try:
        price = float(pricedigit)
    except (ValueError, OverflowError):
        print("Please enter a valid price!")
        return None
    if not valid_price(price):
        return None
    return price

def read_quantity(prompt):
    quantity = input(prompt).strip()
    try:
        if not quantity.isascii() or not quantity.isdigit() or len(quantity) > 100:
            raise ValueError("Enter a whole number with up to 100 digits")
        return int(quantity)
    except ValueError as error:
        print(f"Please enter a valid quantity! {error}")
        return None

def display_menu():
    print("\n1. Add product\n2. Restock\n3. Record sale\n4. Inventory\n5. Search\n6. Update\n7. Low stock\n8. Transaction history\n9. Save data\n10. Load data\n0. Quit")

def main():
    products = {}
    sales = []
    try:
        products, sales = load_data()
    except (OSError, ValueError, TypeError, OverflowError) as error:
        print(f"Could not load data: {error}")
    while True:
        display_menu()
        choice = input("Choice: ").strip()
        if choice == "1":
            sku = input("Please enter the SKU: ")
            item = input("Please enter the item: ")
            category = input("Please enter the category: ")
            price = read_price()
            quantity = read_quantity("Please enter the starting quantity: ")
            threshold = read_quantity("Please enter the low-stock threshold: ")
            if add_product(products, sku, item, category, price, quantity, threshold):
                print("Product added!")
            else:
                print("Invalid or duplicate product!")
        elif choice == "2":
            product = find_product(products, input("Please enter the SKU: "))
            quantity = read_quantity("Please enter the number to restock: ")
            if restock(product, quantity, sales):
                print("Restocked!")
            else:
                print("Restock rejected!")
        elif choice == "3":
            product = find_product(products, input("Please enter the SKU: "))
            quantity = read_quantity("Please enter the number you would like to buy: ")
            totalprice = record_sale(product, quantity, sales)
            if totalprice is not None:
                receipt(product, quantity, totalprice)
            else:
                print("Sale rejected!")
        elif choice == "4":
            inventory_report(products.values())
        elif choice == "5":
            inventory_report(search_products(products, input("Please enter the item name: ")))
        elif choice == "6":
            product = find_product(products, input("Please enter the SKU: "))
            item = input("Please enter the item: ")
            category = input("Please enter the category: ")
            price = read_price()
            threshold = read_quantity("Please enter the low-stock threshold: ")
            active = input("Active (y/n): ").strip().lower()
            if active in ("y", "n") and update_product(product, item, category, price, threshold, active == "y"):
                print("Updated!")
            else:
                print("Update rejected!")
        elif choice == "7":
            low_stock_report(products)
        elif choice == "8":
            sales_history(sales)
        elif choice == "9":
            try:
                save_data(products, sales)
                print("Data saved!")
            except (OSError, ValueError, TypeError, OverflowError) as error:
                print(f"Could not save data: {error}")
        elif choice == "10":
            try:
                products, sales = load_data()
                print("Data loaded!")
            except (OSError, ValueError, TypeError, OverflowError) as error:
                print(f"Could not load data: {error}")
        elif choice == "0":
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nExiting program.")