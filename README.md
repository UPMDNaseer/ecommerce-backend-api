# E-commerce Backend API

A production-ready REST API for an e-commerce platform, built with **FastAPI** and **SQLAlchemy** using a clean, layered architecture. Includes JWT authentication, role-based access control, product catalog management, shopping cart, order checkout, Docker support, and automated tests.

## Features

- **JWT Authentication** — secure signup/login with bcrypt password hashing
- **Role-based access control** — customer vs admin permissions
- **Product catalog** — CRUD, search, category filtering, price range filtering, pagination
- **Category management** — admin-only create/delete
- **Shopping cart** — add, update, remove, clear items per user
- **Order checkout** — validates stock, computes totals, decrements inventory atomically
- **Order status tracking** — pending → confirmed → shipped → delivered
- **API versioning** — all routes under `/api/v1`
- **Automated tests** — pytest suite with isolated in-memory SQLite
- **Dockerized** — `Dockerfile` + `docker-compose.yml` (API + PostgreSQL)
- **Auto-generated docs** — Swagger UI at `/docs`, ReDoc at `/redoc`

## Tech Stack

- **Framework:** FastAPI
- **ORM:** SQLAlchemy 2.0
- **Database:** SQLite (default) / PostgreSQL (Docker/production)
- **Auth:** JWT (python-jose) + Passlib (bcrypt)
- **Validation:** Pydantic v2
- **Testing:** pytest + httpx TestClient

## Project Structure

```
ecommerce-backend-api/
├── app/
│   ├── main.py                    # App factory, middleware, route mounting
│   │
│   ├── core/                       # Cross-cutting config & security
│   │   ├── config.py                # Environment-based settings
│   │   └── security.py              # JWT + password hashing
│   │
│   ├── db/                          # Database setup
│   │   ├── base_class.py             # SQLAlchemy declarative Base
│   │   └── session.py                 # Engine, SessionLocal, get_db, init_db
│   │
│   ├── models/                      # SQLAlchemy ORM models (one file per entity)
│   │   ├── user.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   └── order.py
│   │
│   ├── schemas/                     # Pydantic request/response schemas
│   │   ├── user.py
│   │   ├── category.py
│   │   ├── product.py
│   │   ├── cart.py
│   │   └── order.py
│   │
│   ├── services/                    # Business logic layer (DB-facing, framework-agnostic)
│   │   ├── auth_service.py
│   │   ├── product_service.py
│   │   ├── cart_service.py
│   │   └── order_service.py
│   │
│   └── api/                         # HTTP layer — thin routers, no business logic
│       ├── deps.py                    # Shared dependencies (get_current_user, get_current_admin)
│       └── v1/
│           ├── router.py               # Aggregates all v1 routers
│           ├── auth.py
│           ├── categories.py
│           ├── products.py
│           ├── cart.py
│           └── orders.py
│
├── tests/
│   ├── conftest.py                  # Pytest fixtures (isolated in-memory DB per test)
│   ├── test_auth.py
│   └── test_products.py
│
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

### Why this structure

- **`api/` (routers)** only handle HTTP concerns — request parsing, status codes, auth guards — and delegate everything else to `services/`.
- **`services/`** hold the actual business logic (checkout math, stock validation, cart merging) independent of FastAPI, which makes it unit-testable and reusable.
- **`models/` vs `schemas/`** are kept separate: SQLAlchemy models define the database shape, Pydantic schemas define the API contract. They're allowed to diverge on purpose.
- **`core/`** holds configuration and security utilities that don't belong to any one feature.
- API versioning (`/api/v1`) means breaking changes later can ship as `/api/v2` without touching existing clients.

## Setup

1. **Clone and enter the project**
   ```bash
   cd ecommerce-backend-api
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   source venv/bin/activate   # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # edit .env and set a strong SECRET_KEY
   ```

5. **Run the server**
   ```bash
   uvicorn app.main:app --reload
   ```

6. **Open the interactive docs**
   Visit `http://127.0.0.1:8000/docs`

### Run with Docker

```bash
docker-compose up --build
```
This spins up the API alongside a PostgreSQL database, no local Python setup needed.

### Run tests

```bash
pytest -v
```

## API Overview

All endpoints are prefixed with `/api/v1`.

| Method | Endpoint                | Description                  | Auth   |
|--------|---------------------------|-------------------------------|--------|
| POST   | `/auth/signup`             | Register a new user           | Public |
| POST   | `/auth/login`               | Login, returns JWT            | Public |
| GET    | `/auth/me`                   | Get current user profile      | User   |
| GET    | `/products/`                 | List/search/filter products   | Public |
| POST   | `/products/`                 | Create product                | Admin  |
| PUT    | `/products/{id}`             | Update product                | Admin  |
| DELETE | `/products/{id}`             | Delete product                | Admin  |
| GET    | `/categories/`                | List categories               | Public |
| POST   | `/categories/`                | Create category               | Admin  |
| GET    | `/cart/`                       | View cart                     | User   |
| POST   | `/cart/`                       | Add item to cart              | User   |
| DELETE | `/cart/{id}`                   | Remove item from cart         | User   |
| POST   | `/orders/checkout`             | Checkout cart into an order   | User   |
| GET    | `/orders/`                     | View order history             | User   |
| PUT    | `/orders/{id}/status`          | Update order status           | Admin  |

## Notes for Reviewers / Resume Context

This project demonstrates:
- Layered architecture (routers → services → models) rather than logic-in-routes
- RESTful API design with proper status codes and error handling
- JWT-based auth with dependency-injected role checks
- Relational data modeling (users, products, categories, cart, orders, order items)
- Transactional checkout logic (stock validated and decremented atomically)
- Automated testing with isolated fixtures
- Containerization for deployment (Docker + docker-compose with PostgreSQL)

## License

MIT
