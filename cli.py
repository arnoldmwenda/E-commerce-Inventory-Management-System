import requests

API_URL = "http://127.0.0.1:5000"

auth_token = None


def auth_headers():
    return {"Authorization": f"Bearer {auth_token}"}


def login():
    global auth_token

    print("=== Login ===")
    username = input("Username: ").strip()
    password = input("Password: ").strip()

    try:
        response = requests.post(f"{API_URL}/login", json={
            "username": username,
            "password": password
        })
    except requests.exceptions.ConnectionError:
        print("Could not connect to the API. Is the Flask server running?")
        return False

    if response.status_code != 200:
        print("Login failed:", response.json().get("error"))
        return False

    auth_token = response.json()["token"]
    print("Login successful!\n")
    return True


def view_inventory():
    """Option 1 - show all items."""
    response = requests.get(f"{API_URL}/inventory", headers=auth_headers())

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
        return

    if response.status_code != 200:
        print("Something went wrong fetching inventory.")
        return

    items = response.json()

    if not items:
        print("Inventory is empty.")
        return

    for item in items:
        print(f"[{item['id']}] {item['product_name']} "
              f"(barcode: {item['barcode']}) - stock: {item['stock']}, price: ${item['price']}")


def view_one_item():
    """Option 2 - show a single item by id."""
    item_id = input("Enter item ID: ").strip()

    if not item_id.isdigit():
        print("ID must be a number.")
        return

    response = requests.get(f"{API_URL}/inventory/{item_id}", headers=auth_headers())

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
        return

    if response.status_code == 404:
        print("Item not found.")
        return

    print(response.json())


def add_product():
    """Option 3 - add a new product."""
    barcode = input("Enter barcode: ").strip()

    stock_input = input("Enter stock: ").strip()
    price_input = input("Enter price: ").strip()

    if not stock_input.isdigit():
        print("Stock must be a whole number.")
        return

    try:
        price = float(price_input)
    except ValueError:
        print("Price must be a number.")
        return

    payload = {
        "barcode": barcode,
        "stock": int(stock_input),
        "price": price
    }

    response = requests.post(f"{API_URL}/inventory", json=payload, headers=auth_headers())

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
    elif response.status_code == 201:
        print("Product added successfully!")
        print(response.json())
    else:
        print("Failed to add product:", response.json().get("error"))


def update_product():
    """Option 4 - update stock/price for an item."""
    item_id = input("Enter item ID to update: ").strip()

    if not item_id.isdigit():
        print("ID must be a number.")
        return

    stock_input = input("New stock (leave blank to skip): ").strip()
    price_input = input("New price (leave blank to skip): ").strip()

    payload = {}

    if stock_input:
        if not stock_input.isdigit():
            print("Stock must be a whole number.")
            return
        payload["stock"] = int(stock_input)

    if price_input:
        try:
            payload["price"] = float(price_input)
        except ValueError:
            print("Price must be a number.")
            return

    if not payload:
        print("Nothing to update.")
        return

    response = requests.patch(f"{API_URL}/inventory/{item_id}", json=payload, headers=auth_headers())

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
    elif response.status_code == 200:
        print("Product updated!")
        print(response.json())
    else:
        print("Failed to update:", response.json().get("error"))


def delete_product():
    """Option 5 - delete an item."""
    item_id = input("Enter item ID to delete: ").strip()

    if not item_id.isdigit():
        print("ID must be a number.")
        return

    response = requests.delete(f"{API_URL}/inventory/{item_id}", headers=auth_headers())

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
    elif response.status_code == 200:
        print(response.json().get("message"))
    else:
        print("Failed to delete:", response.json().get("error"))


def search_openfoodfacts():
    """Option 6 - search OpenFoodFacts directly."""
    print("Search by (1) barcode or (2) name?")
    choice = input("> ").strip()

    if choice == "1":
        barcode = input("Enter barcode: ").strip()
        response = requests.get(f"{API_URL}/search", params={"barcode": barcode}, headers=auth_headers())
    elif choice == "2":
        name = input("Enter product name: ").strip()
        response = requests.get(f"{API_URL}/search", params={"name": name}, headers=auth_headers())
    else:
        print("Invalid choice.")
        return

    if response.status_code == 401:
        print("Session expired or invalid. Please log in again.")
    elif response.status_code == 200:
        print(response.json())
    else:
        print("Search failed:", response.json().get("error"))


def show_menu():
    """Print the menu options."""
    print("\n======== INVENTORY MENU ========")
    print("1. View inventory")
    print("2. View one item")
    print("3. Add product")
    print("4. Update product")
    print("5. Delete product")
    print("6. Search OpenFoodFacts")
    print("7. Exit")


def main():
    """Main loop for the CLI. Logs in first, then shows the menu."""
    if not login():
        return

    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                view_inventory()
            elif choice == "2":
                view_one_item()
            elif choice == "3":
                add_product()
            elif choice == "4":
                update_product()
            elif choice == "5":
                delete_product()
            elif choice == "6":
                search_openfoodfacts()
            elif choice == "7":
                print("Goodbye!")
                break
            else:
                print("Invalid option, try again.")
        except requests.exceptions.ConnectionError:
            print("Could not connect to the API. Is the Flask server running?")


if __name__ == "__main__":
    main()
