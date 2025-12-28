import os

RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RESET = "\033[0m"

# ===============================
#  LECTOR DE PROVEEDORES DESDE TXT
# ===============================
def load_providers_from_txt(filename="providers.txt"):
    # Construir ruta absoluta al archivo para evitar FileNotFoundError
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, filename)

    providers = []
    current_provider = None

    with open(file_path, "r") as file:
        for line in file:
            line = line.strip()

            if line.startswith("PROVIDER:"):
                if current_provider:
                    providers.append(current_provider)

                provider_name = line.split("PROVIDER:")[1].strip()
                current_provider = {"PROVIDER": provider_name, "PRODUCTS": []}

            elif line.startswith("PRODUCT:"):
                data = line.replace("PRODUCT:", "").strip().split("|")
                name, brand, type_, id_, price, quantity, desc = [d.strip() for d in data]

                product = {
                    "NAME": name,
                    "BRAND": brand,
                    "TYPE": type_,
                    "ID": int(id_),
                    "PRICE": float(price),
                    "QUANTITY": int(quantity),
                    "DESCRIPTION": desc
                }

                current_provider["PRODUCTS"].append(product)

        if current_provider:
            providers.append(current_provider)

    return providers


# ===============================
#   CARGAR PROVEEDORES DESDE TXT
# ===============================
providers = load_providers_from_txt()



storage = []
sales_history = []

# ============================================================
#                       ORDER AS CUSTOMER
# ============================================================
def order_as_customer():
    search = input("ENTER PRODUCT TYPE: ").upper()

    matches = []

    for prov in providers:
        for p in prov["PRODUCTS"]:
            if p["TYPE"] == search:
                matches.append(p)
                print(f"\nPROVIDER: {prov['PROVIDER']}")
                print(
                    f"NAME: {p['NAME'].ljust(25)} | "
                    f"ID: {str(p['ID']).ljust(8)} | "
                    f"BRAND: {p['BRAND'].ljust(15)} | "
                    f"PRICE: {str(p['PRICE']).ljust(8)} | "
                    f"AVAILABLE: {str(p['QUANTITY']).ljust(5)} | "
                    f"DESCRIPTION: {p['DESCRIPTION']}"
                )

    if len(matches) == 0:
        print(f"\n{RED}NO MATCHES FOUND.{RESET}")
        return

    choice = int(input("\nENTER ID TO BUY: "))

    selected = None
    for prov in providers:
        for p in prov["PRODUCTS"]:
            if p["ID"] == choice:
                selected = p

    if selected is None:
        print(f"{RED}INVALID ID.{RESET}")
        return

    in_storage = next((item for item in storage if item["ID"] == selected["ID"]), None)
    space = 10 - (in_storage["QUANTITY"] if in_storage else 0)

    if space == 0:
        print(f"{YELLOW}STORAGE LIMIT REACHED. CANNOT ADD MORE UNITS OF THIS PRODUCT.{RESET}")
        return

    while True:
        qty = int(input(f"ENTER QUANTITY (1-7, max {space}): "))
        if qty < 1 or qty > 7:
            print(f"{RED}INVALID QUANTITY. MUST BE BETWEEN 1 AND 7.{RESET}")
            continue

        if qty > selected["QUANTITY"]:
            print(f"{RED}NOT ENOUGH STOCK. ONLY {selected['QUANTITY']} UNITS AVAILABLE.{RESET}")
            continue

        if qty > space:
            print(f"{YELLOW}STORAGE LIMIT REACHED. YOU CAN ADD UP TO {space} MORE UNITS.{RESET}")
            continue

        if in_storage:
            in_storage["QUANTITY"] += qty
        else:
            storage.append({
                "NAME": selected["NAME"],
                "ID": selected["ID"],
                "BRAND": selected["BRAND"],
                "PRICE": selected["PRICE"],
                "QUANTITY": qty
            })

        selected["QUANTITY"] -= qty
        total_in_storage = in_storage["QUANTITY"] if in_storage else qty
        print(f"{GREEN}PRODUCT SUCCESSFULLY ADDED TO STORAGE. TOTAL IN STORAGE: {total_in_storage}{RESET}")
        break

# ============================================================
#                       ORDER AS SELLER
# ============================================================
def order_as_seller():
    if len(storage) == 0:
        print(f"{RED}NO ITEMS IN STORAGE.{RESET}")
        return

    print("\n---- STORAGE ----")
    for p in storage:
        print(
            f"{p['NAME'].ljust(25)} "
            f"ID: {str(p['ID']).ljust(8)} "
            f"BRAND: {p['BRAND'].ljust(15)} "
            f"QTY: {str(p['QUANTITY']).ljust(3)} "
            f"PRICE: {p['PRICE']}"
        )

    choice = int(input("\nENTER ID TO SELL: "))

    selected = next((item for item in storage if item["ID"] == choice), None)
    if selected is None:
        print(f"{RED}INVALID ID.{RESET}")
        return

    while True:
        if selected["QUANTITY"] <= 3:
            print(f"{YELLOW}NOT ENOUGH STOCK, ITEM IS RESTOCKING.{RESET}")
            return

        qty = int(input("ENTER QUANTITY TO SELL: "))

        if qty < 1:
            print(f"{RED}INVALID QUANTITY.{RESET}")
            continue

        if selected["QUANTITY"] - qty < 3:
            print(f"{YELLOW}NOT ENOUGH STOCK. YOU MUST LEAVE AT LEAST 3 UNITS. AVAILABLE: {selected['QUANTITY']}{RESET}")
            continue

        selected["QUANTITY"] -= qty
        sales_history.append({
            "NAME": selected["NAME"],
            "ID": selected["ID"],
            "QTY": qty,
            "PRICE": selected["PRICE"]
        })
        print(f"{GREEN}\nSALE COMPLETED. REMAINING STOCK: {selected['QUANTITY']}{RESET}")
        break

# ============================================================
#                           DISPLAY ITEMS
# ============================================================
def display_items():
    if len(storage) == 0:
        print(f"{RED}NO ITEMS IN STORAGE.{RESET}")
        return

    print("\n------ STORAGE ITEMS ------")
    for p in storage:
        print(
            f"{p['NAME'].ljust(25)} "
            f"ID: {str(p['ID']).ljust(8)} "
            f"BRAND: {p['BRAND'].ljust(15)} "
            f"QTY: {str(p['QUANTITY']).ljust(3)} "
            f"PRICE: {p['PRICE']}"
        )

# ============================================================
#                           DELETE ITEM
# ============================================================
def delete_item():
    if len(storage) == 0:
        print(f"{RED}NO ITEMS TO DELETE.{RESET}")
        return

    choice = int(input("ENTER ID TO DELETE: "))

    for p in storage:
        if p["ID"] == choice:
            storage.remove(p)
            print(f"{GREEN}ITEM REMOVED.{RESET}")
            return

    print(f"{RED}ID NOT FOUND.{RESET}")

# ============================================================
#                           EDIT ITEM
# ============================================================
def edit_item():
    if len(storage) == 0:
        print(f"{RED}NO ITEMS TO EDIT.{RESET}")
        return

    choice = int(input("ENTER ID TO EDIT: "))

    for p in storage:
        if p["ID"] == choice:
            print("\n1. EDIT PRICE")
            print("2. EDIT QUANTITY")
            op = int(input("OPTION: "))
            if op == 1:
                p["PRICE"] = float(input("NEW PRICE: "))
            elif op == 2:
                p["QUANTITY"] = int(input("NEW QUANTITY: "))
            print(f"{GREEN}ITEM UPDATED.{RESET}")
            return

    print(f"{RED}ID NOT FOUND.{RESET}")

# ============================================================
#                        VIEW SALES HISTORY
# ============================================================
def view_sales_history():
    if len(sales_history) == 0:
        print(f"{RED}NO SALES YET.{RESET}")
        return

    print("\n------ SALES HISTORY ------")
    for s in sales_history:
        print(
            f"{s['NAME'].ljust(25)} "
            f"ID: {str(s['ID']).ljust(8)} "
            f"QTY: {str(s['QTY']).ljust(3)} "
            f"PRICE: {s['PRICE']}"
        )

# ============================================================
#                          MENU
# ============================================================
while True:
    print("\n---- MAIN MENU ----")
    print("1. ORDER AS CUSTOMER")
    print("2. ORDER AS SELLER")
    print("3. DISPLAY ITEMS")
    print("4. DELETE ITEM")
    print("5. EDIT ITEM")
    print("6. VIEW SALES HISTORY")
    print("7. EXIT")

    op = input("\nENTER OPTION: ").upper()

    match op:
        case "1":
            order_as_customer()
        case "2":
            order_as_seller()
        case "3":
            display_items()
        case "4":
            delete_item()
        case "5":
            edit_item()
        case "6":
            view_sales_history()
        case "7":
            print(f"{GREEN}EXITING...{RESET}")
            break
        case _:
            print(f"{RED}INVALID OPTION.{RESET}")
