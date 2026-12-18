# ShopStack — Full-Stack Django E-Commerce Project

A clean, modular full-stack Django e-commerce backend and storefront built with **Django 6.1.1** and **SQLite** (zero external dependencies).

## Features

- **Storefront & Catalog (`store`)**: Categories, products with SKU/slug/stock tracking, INR (`₹`) pricing with Indian number formatting, bespoke SVG visuals, search, sorting, pagination, and related items.
- **Persistent Cart & Orders (`orders`)**: Guest session carts that automatically merge into user carts on login/signup, atomic checkout with `select_for_update()` stock validation/decrement, order confirmation, and order history.
- **Accounts (`accounts`)**: Custom `User` model with phone & shipping address defaults, signup, login, logout, and profile management.
- **Django Admin**: Customized admin views for users, categories, products (with inline price/stock editing), carts, and orders.
- **JSON API (`/api/`)**: Built-in JSON endpoints for health checks, catalog browsing, cart management, and checkout.

## Quick Start

```bash
python3 manage.py migrate
python3 manage.py seed_store
python3 manage.py createsuperuser
python3 manage.py runserver
```

Then visit:
- Storefront: `http://127.0.0.1:8000/`
- Admin: `http://127.0.0.1:8000/admin/`
- API Health: `http://127.0.0.1:8000/api/health/`

## JSON API Endpoints

- `GET /api/health/` — Service & DB health check
- `GET /api/products/` — Paginated product list (`?category=`, `?q=`, `?sort=`, `?page=`)
- `GET /api/products/<slug>/` — Product detail
- `GET /api/cart/` — Current cart contents & subtotal
- `POST /api/cart/items/` — Add item (`{"product_id": 1, "quantity": 2}`; requires CSRF token in browser/session)
- `PATCH / DELETE /api/cart/items/<item_id>/` — Update quantity or remove item
- `GET / POST /api/orders/` — List authenticated user's orders (`GET`) or place an order from cart (`POST`)
- `GET /api/orders/<order_number>/` — Order details (owner/session-authorized)

## Running Tests

```bash
python3 manage.py test
```

