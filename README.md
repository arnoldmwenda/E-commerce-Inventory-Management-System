# E-Commerce Inventory Admin Portal

A small Flask project for a class assignment. It's a REST API for managing
store inventory, plus a command-line app that talks to the API. Product
details (name, brand, ingredients) are pulled automatically from the
[OpenFoodFacts](https://world.openfoodfacts.org/) API using the product's
barcode.

This version adds simple **login-based authentication** — you have to log
in and get a token before you can use any of the inventory routes.

## Project Overview

The idea is that a store employee can add a product just by scanning/typing
its barcode. The app looks the barcode up on OpenFoodFacts to get the
product name, brand, and ingredients, and the employee just types in the
stock count and price. Everything is stored in a Python list in memory
(no real database — it resets every time you restart the server).

Since this is an admin portal, all the inventory routes are locked behind
a login. You send your username/password once to `/login`, get back a
token, and then include that token on every other request.

## Features

- REST API for inventory (GET, POST, PATCH, DELETE)
- Login endpoint that issues a JWT (JSON Web Token)
- All inventory/search routes require a valid token
- Automatic product lookup via OpenFoodFacts when adding items
- Search OpenFoodFacts directly by barcode or product name
- Command-line client that logs in first, then shows the menu
- Basic input validation (missing fields, wrong types, duplicate barcodes)
- Unit tests with pytest and mocked HTTP requests

## Technologies Used

- Python 3
- Flask
- Requests
- Pytest
- PyJWT (for the login tokens)

## Project Structure

```
ecommerce-admin/
├── app.py                     # Flask app entry point
├── routes.py                  # API routes (all protected by login)
├── auth.py                     # Login route + token_required decorator
├── inventory.py                # In-memory "database" + helper functions
├── sample_data.py              # Starter inventory data
├── cli.py                      # Command-line client (logs in first)
├── services/
│   └── openfoodfacts.py        # OpenFoodFacts API wrapper
├── tests/
│   ├── test_api.py
│   ├── test_auth.py
│   ├── test_cli.py
│   └── test_openfoodfacts.py
├── requirements.txt
└── README.md
```

## Installation

```bash
git clone <your-repo-url>
cd ecommerce-admin
python -m venv venv
source venv/bin/activate     # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Server

```bash
python app.py
```

The API runs at `http://127.0.0.1:5000` with debug mode on.

## Login Credentials

There's one hardcoded admin account for this project (no sign-up flow,
just a login):

```
username: admin
password: admin123
```

## Running the CLI

In a separate terminal (server must already be running):

```bash
python cli.py
```

It'll ask for your username and password first. If login succeeds, you'll
see the normal menu. If your session expires (tokens last 60 minutes),
just restart the CLI and log in again.

## Running Tests

```bash
pytest
```

All OpenFoodFacts calls are mocked in the tests, so you don't need an
internet connection to run them.

---

## API Documentation

### POST /login
Log in and get a token. This is the only route that doesn't require
a token itself.

**Request body:**
```json
{ "username": "admin", "password": "admin123" }
```

- `200 OK` — returns `{ "token": "...", "expires_in_minutes": 60 }`
- `400 Bad Request` — missing username or password
- `401 Unauthorized` — wrong username/password

```bash
curl -X POST http://127.0.0.1:5000/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Every route below needs the token from this step, sent as a header:

```
Authorization: Bearer <token>
```

### GET /inventory
Returns every item in the inventory.

**Success:** `200 OK`
```json
[
  { "id": 1, "barcode": "3017620422003", "product_name": "Nutella", "brand": "Ferrero", "ingredients": "...", "stock": 25, "price": 4.99 }
]
```

- `401 Unauthorized` — missing or invalid token

### GET /inventory/\<id>
Returns a single item.

- `200 OK` — item found
- `401 Unauthorized` — missing or invalid token
- `404 Not Found` — no item with that id

```bash
curl http://127.0.0.1:5000/inventory/1 -H "Authorization: Bearer $TOKEN"
```

### POST /inventory
Creates a new item. Looks up the barcode on OpenFoodFacts to fill in
`product_name`, `brand`, and `ingredients`.

**Request body:**
```json
{ "barcode": "3017620422003", "stock": 20, "price": 4.99 }
```

- `201 Created` — item added
- `400 Bad Request` — missing barcode, invalid stock/price, or duplicate barcode
- `401 Unauthorized` — missing or invalid token

```bash
curl -X POST http://127.0.0.1:5000/inventory \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"barcode":"3017620422003","stock":20,"price":4.99}'
```

### PATCH /inventory/\<id>
Updates `stock` and/or `price`. Doesn't touch product info.

**Request body:**
```json
{ "price": 5.99, "stock": 15 }
```

- `200 OK` — updated
- `400 Bad Request` — invalid values or empty body
- `401 Unauthorized` — missing or invalid token
- `404 Not Found` — item doesn't exist

```bash
curl -X PATCH http://127.0.0.1:5000/inventory/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"price":5.99,"stock":15}'
```

### DELETE /inventory/\<id>
Removes an item.

- `200 OK` — deleted, returns a confirmation message
- `401 Unauthorized` — missing or invalid token
- `404 Not Found` — item doesn't exist

```bash
curl -X DELETE http://127.0.0.1:5000/inventory/1 -H "Authorization: Bearer $TOKEN"
```

### GET /search
Searches OpenFoodFacts directly (doesn't touch the inventory list).
Use either `barcode` or `name`, not both.

- `200 OK` — result(s) found
- `400 Bad Request` — no query parameter given
- `401 Unauthorized` — missing or invalid token
- `404 Not Found` — barcode search came up empty

```bash
curl "http://127.0.0.1:5000/search?barcode=3017620422003" -H "Authorization: Bearer $TOKEN"
curl "http://127.0.0.1:5000/search?name=Nutella" -H "Authorization: Bearer $TOKEN"
```

### Which route does the CLI call?

| CLI Menu Option        | Route Called            |
|-------------------------|--------------------------|
| (login prompt)            | `POST /login`             |
| 1. View inventory        | `GET /inventory`         |
| 2. View one item         | `GET /inventory/<id>`    |
| 3. Add product           | `POST /inventory`        |
| 4. Update product        | `PATCH /inventory/<id>`  |
| 5. Delete product        | `DELETE /inventory/<id>` |
| 6. Search OpenFoodFacts  | `GET /search`            |

---

## Example CLI Session

```
=== Login ===
Username: admin
Password: admin123
Login successful!

======== INVENTORY MENU ========
1. View inventory
2. View one item
3. Add product
4. Update product
5. Delete product
6. Search OpenFoodFacts
7. Exit
Choose an option: 3
Enter barcode: 3017620422003
Enter stock: 20
Enter price: 4.99
Product added successfully!
{'id': 3, 'barcode': '3017620422003', 'product_name': 'Nutella', ...}

======== INVENTORY MENU ========
...
Choose an option: 1
[1] Nutella (barcode: 3017620422003) - stock: 25, price: $4.99
[2] Coca-Cola (barcode: 5449000000996) - stock: 50, price: $1.5
[3] Nutella (barcode: 3017620422003) - stock: 20, price: $4.99

Choose an option: 7
Goodbye!
```

## How the Auth Works (short version)

- `auth.py` has one hardcoded user (`admin` / `admin123`), with the password
  stored hashed using `werkzeug.security.generate_password_hash` — not as
  plain text.
- `POST /login` checks the username/password and, if correct, returns a
  signed JWT that's valid for 60 minutes.
- The `@token_required` decorator wraps every inventory/search route. It
  checks for an `Authorization: Bearer <token>` header and verifies the
  token before letting the request through. If the header is missing, the
  token is invalid, or it's expired, it returns `401 Unauthorized`.
- The secret key used to sign tokens comes from the `SECRET_KEY` environment
  variable, falling back to a dev default if it's not set.

## Future Improvements

- Replace the in-memory list with a real database (e.g. SQLite + SQLAlchemy)
- Store users in a database instead of one hardcoded account
- Add roles (e.g. admin vs. read-only staff)
- Add pagination for `GET /inventory` once the list gets big
- Dockerize the app for easier setup
- Add logging instead of print statements

## Notes

This was built as a learning project, so the "database" is just a Python
list that resets on restart, and there's only one hardcoded login — both
intentional simplifications for the assignment, not bugs.
