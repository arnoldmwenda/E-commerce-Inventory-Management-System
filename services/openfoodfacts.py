
import requests

BASE_URL = "https://world.openfoodfacts.org"
TIMEOUT = 5  


def get_product_by_barcode(barcode):
   
    url = f"{BASE_URL}/api/v0/product/{barcode}.json"

    try:
        response = requests.get(url, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        print("OpenFoodFacts request timed out.")
        return None
    except requests.exceptions.RequestException as e:
        print(f"OpenFoodFacts request failed: {e}")
        return None

    if response.status_code != 200:
        return None

    data = response.json()

    if data.get("status") != 1:
        return None

    return _extract_fields(data.get("product", {}), barcode)


def search_products_by_name(name):
    
    url = f"{BASE_URL}/cgi/search.pl"
    params = {
        "search_terms": name,
        "search_simple": 1,
        "json": 1,
        "page_size": 10
    }

    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        print("OpenFoodFacts request timed out.")
        return []
    except requests.exceptions.RequestException as e:
        print(f"OpenFoodFacts request failed: {e}")
        return []

    if response.status_code != 200:
        return []

    data = response.json()
    products = data.get("products", [])

    results = []
    for product in products:
        barcode = product.get("code", "")
        results.append(_extract_fields(product, barcode))

    return results


def _extract_fields(product, barcode):
    
    return {
        "barcode": barcode,
        "product_name": product.get("product_name", "Unknown product"),
        "brand": product.get("brands", "Unknown brand"),
        "ingredients": product.get("ingredients_text", "No ingredients listed")
    }
