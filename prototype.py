item = input("Please enter the item: ")
price = input("Please enter the price: ")
quantity = input("Please enter the number you would like to buy: ")
pricedigit = ""
if quantity.isdigit():
    quantity = int(quantity)
    for char in price:
        if char.isdigit() or char ==".":
            pricedigit = pricedigit+char
        else:
            if not char == "$":
                print("Please enter a valid price!")
    totalprice= float(pricedigit)*int(quantity)
    print(f"Your price for your {item}s is: ${totalprice:.2f}!")

else:
    print("Please enter a valid quantity!")