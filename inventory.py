

from sample_data import sample_inventory

inventory = list(sample_inventory)

next_id = max((item["id"] for item in inventory), default=0) + 1


def get_all_items():
    return inventory


def get_item_by_id(item_id):
    for item in inventory:
        if item["id"] == item_id:
            return item
    return None


def barcode_exists(barcode):
    for item in inventory:
        if item["barcode"] == barcode:
            return True
    return False


def add_item(product_info, stock, price):
    global next_id

    new_item = {
        "id": next_id,
        "barcode": product_info.get("barcode", ""),
        "product_name": product_info.get("product_name", "Unknown product"),
        "brand": product_info.get("brand", "Unknown brand"),
        "ingredients": product_info.get("ingredients", "No ingredients listed"),
        "stock": stock,
        "price": price
    }

    inventory.append(new_item)
    next_id += 1

    return new_item


def update_item(item_id, updates):
    item = get_item_by_id(item_id)
    if item is None:
        return None

    if "stock" in updates:
        item["stock"] = updates["stock"]
    if "price" in updates:
        item["price"] = updates["price"]

    return item


def delete_item(item_id):
    item = get_item_by_id(item_id)
    if item is None:
        return False

    inventory.remove(item)
    return True
