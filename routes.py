

from flask import Blueprint, request, jsonify
import inventory
from services import openfoodfacts
from auth import token_required

api = Blueprint("api", __name__)


@api.route("/inventory", methods=["GET"])
@token_required
def list_inventory():
    return jsonify(inventory.get_all_items()), 200


@api.route("/inventory/<int:item_id>", methods=["GET"])
@token_required
def get_inventory_item(item_id):
    item = inventory.get_item_by_id(item_id)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    return jsonify(item), 200


@api.route("/inventory", methods=["POST"])
@token_required
def create_inventory_item():
   
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    barcode = data.get("barcode")
    stock = data.get("stock")
    price = data.get("price")

    # basic validation
    if not barcode:
        return jsonify({"error": "barcode is required"}), 400

    if inventory.barcode_exists(barcode):
        return jsonify({"error": "An item with this barcode already exists"}), 400

    if not isinstance(stock, int) or stock < 0:
        return jsonify({"error": "stock must be a non-negative integer"}), 400

    if not isinstance(price, (int, float)) or price < 0:
        return jsonify({"error": "price must be a non-negative number"}), 400

    product_info = openfoodfacts.get_product_by_barcode(barcode)

    if product_info is None:
        product_info = {"barcode": barcode}

    new_item = inventory.add_item(product_info, stock, price)
    return jsonify(new_item), 201


@api.route("/inventory/<int:item_id>", methods=["PATCH"])
@token_required
def update_inventory_item(item_id):
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be JSON"}), 400

    updates = {}

    if "stock" in data:
        if not isinstance(data["stock"], int) or data["stock"] < 0:
            return jsonify({"error": "stock must be a non-negative integer"}), 400
        updates["stock"] = data["stock"]

    if "price" in data:
        if not isinstance(data["price"], (int, float)) or data["price"] < 0:
            return jsonify({"error": "price must be a non-negative number"}), 400
        updates["price"] = data["price"]

    if not updates:
        return jsonify({"error": "Nothing to update, provide stock and/or price"}), 400

    item = inventory.update_item(item_id, updates)

    if item is None:
        return jsonify({"error": "Item not found"}), 404

    return jsonify(item), 200


@api.route("/inventory/<int:item_id>", methods=["DELETE"])
@token_required
def delete_inventory_item(item_id):
    deleted = inventory.delete_item(item_id)

    if not deleted:
        return jsonify({"error": "Item not found"}), 404

    return jsonify({"message": f"Item {item_id} deleted"}), 200


@api.route("/search", methods=["GET"])
@token_required
def search_openfoodfacts():
    barcode = request.args.get("barcode")
    name = request.args.get("name")

    if not barcode and not name:
        return jsonify({"error": "Provide a barcode or name query parameter"}), 400

    if barcode:
        product = openfoodfacts.get_product_by_barcode(barcode)
        if product is None:
            return jsonify({"error": "Product not found"}), 404
        return jsonify(product), 200

    results = openfoodfacts.search_products_by_name(name)
    return jsonify(results), 200
