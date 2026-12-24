# Product Management API

A modular REST API built with **FastAPI**, **Pydantic**, **SQLAlchemy 2.x**, and **PostgreSQL**. The application provides product CRUD operations, request validation, filtering, keyword search, pagination, database constraints, and automated tests.

## Features

- Create, retrieve, update, partially update, and delete products.
- Validate request and response data with Pydantic.
- Persist product records in PostgreSQL using SQLAlchemy ORM.
- Filter products by minimum and maximum price.
- Search product names using case-insensitive keyword matching (`ilike`).
- Paginate product listings with `skip` and `limit`.
- Use FastAPI dependency injection for reusable request dependencies and database sessions.
- Handle missing records and database integrity errors.
- Test API behavior with pytest and FastAPI's `TestClient`.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic |
| ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| PostgreSQL driver | Psycopg 3 |
| Environment configuration | python-dotenv |
| Testing | pytest, pytest-cov, HTTPX |

## Project structure

The structure below reflects the modular layout used in this project. If your local repository contains additional files, keep those files in place.

```text
fastapi_product_management/
│
├── app/
│   ├── main.py
│   │
│   ├── database/
│   │   ├── base.py
│   │   └── connection.py
│   │
│   ├── dependencies/
│   │   ├── database.py
│   │   └── product.py
│   │
│   ├── models/
│   │   └── product.py
│   │
│   ├── routers/
│   │   └── product.py
│   │
│   └── schemas/
│       └── product.py
│
├── tests/
│
├── .env
├── .env.example
├── .gitignore
├── create_tables.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

### Main module responsibilities

| Module | Responsibility |
|---|---|
| `app/main.py` | Creates the FastAPI application and registers routers. |
| `app/routers/product.py` | Defines product API endpoints and coordinates request handling. |
| `app/schemas/product.py` | Defines Pydantic request and response schemas. |
| `app/models/product.py` | Defines the SQLAlchemy Product ORM model and database constraints. |
| `app/database/base.py` | Defines the declarative base used by ORM models. |
| `app/database/connection.py` | Loads database configuration and creates the SQLAlchemy engine and session factory. |
| `app/dependencies/database.py` | Provides database-session dependency logic. |
| `app/dependencies/product.py` | Provides reusable product filters and other product dependencies. |
| `tests/` | Contains automated tests for application behavior. |
| `create_tables.py` | Creates database tables from the registered SQLAlchemy metadata, if used by the current setup. |

## Application request flow

```text
Client
  |
  v
Uvicorn (ASGI server)
  |
  v
FastAPI application
  |
  v
Product router
  |
  +----> Request validation (Pydantic)
  |
  +----> Dependencies (filters / database session)
  |
  v
SQLAlchemy ORM
  |
  v
PostgreSQL
  |
  v
Response validation and serialization
  |
  v
Client
```

Pydantic schemas and SQLAlchemy models have different responsibilities: schemas validate and serialize API data, while ORM models represent persisted database records.

## Prerequisites

Install the following before running the application:

- Python (the project has been developed in a Python 3.14 environment; use the version configured for your repository).
- PostgreSQL server.
- Git (optional, for cloning and version control).

Check your installed versions:

```powershell
python --version
psql --version
```

If `psql` is not on your Windows `PATH`, use the full path to `psql.exe` from your PostgreSQL installation.

## Setup

### 1. Clone the repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd fastapi_product_management
```

If the repository is already on your computer, open PowerShell in the project root instead.

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the execution-policy guidance appropriate for your machine, or run commands through the virtual environment's Python executable directly.

### 3. Upgrade pip and install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

Open `psql` or pgAdmin and create the application database:

```sql
CREATE DATABASE product_management_db;
```

The application database name can be changed through the environment variables described below.

### 5. Configure environment variables

Create a local `.env` file in the project root. Do not commit this file.

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_USER=postgres
DB_PASSWORD=your_local_postgres_password
```

The values above are example local configuration. Use your own PostgreSQL credentials. Keep `.env` out of version control and never put real credentials in this README.

The committed `.env.example` should contain placeholder values only, for example:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_USER=postgres
DB_PASSWORD=change_me
```

### 6. Create database tables

If your project uses the supplied table-creation script, run:

```powershell
python create_tables.py
```

Run this from the project root. If the project later adopts Alembic migrations, use migrations to manage schema changes rather than relying on `create_all()` for production deployments.

## Run the API

From the project root, with the virtual environment activated:

```powershell
python -m uvicorn app.main:app --reload
```

The development server will normally be available at:

| Resource | URL |
|---|---|
| Root endpoint | http://127.0.0.1:8000/ |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |

Use `/docs` to explore and execute the API endpoints interactively.

## API endpoints

The product router exposes the following operations:

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Returns the API welcome/status response. |
| `POST` | `/products/` | Creates a product. |
| `GET` | `/products/` | Lists products; supports filters and pagination. |
| `GET` | `/products/{product_id}` | Retrieves one product by ID. |
| `PUT` | `/products/{product_id}` | Replaces the editable product fields. |
| `PATCH` | `/products/{product_id}` | Partially updates supplied product fields. |
| `DELETE` | `/products/{product_id}` | Deletes a product by ID. |
| `GET` | `/products/resource-test` | Demonstrates a yield-based resource dependency. |

> Route registration order matters when static routes and dynamic path parameters share the same path prefix. Keep static routes such as `/products/resource-test` before a catch-all route such as `/products/{product_id}`.

### Create a product

**Request**

```http
POST /products/
Content-Type: application/json
```

```json
{
  "product_id": 101,
  "name": "Wireless Mouse",
  "price": 799.00,
  "quantity": 25
}
```

The request schema validates the product identifier, non-empty name, positive price, and non-negative quantity.

### List products

```http
GET /products/?skip=0&limit=10
```

Supported query parameters:

| Parameter | Purpose |
|---|---|
| `min_price` | Filters products at or above the minimum price. |
| `max_price` | Filters products at or below the maximum price. |
| `keyword` | Searches product names using case-insensitive matching. |
| `skip` | Number of records to skip; defaults to `0`. |
| `limit` | Maximum number of records to return; defaults to `10` and is capped at `100`. |

Example:

```http
GET /products/?min_price=100&max_price=2000&keyword=mouse&skip=0&limit=10
```

The price filter validates that prices are positive and that the minimum does not exceed the maximum.

### Retrieve a product

```http
GET /products/101
```

### Replace a product (PUT)

PUT is used for a full update of the editable product fields. Supply all required fields in the request body.

```http
PUT /products/101
Content-Type: application/json
```

```json
{
  "product_id": 101,
  "name": "Wireless Mouse Pro",
  "price": 999.00,
  "quantity": 30
}
```

### Partially update a product (PATCH)

PATCH updates only the fields supplied by the client.

```http
PATCH /products/101
Content-Type: application/json
```

```json
{
  "price": 899.00,
  "quantity": 20
}
```

The update schema uses `model_dump(exclude_unset=True)` so omitted fields are not overwritten by schema defaults. In the current implementation, explicitly supplied `null` values are rejected for editable fields.

### Delete a product

```http
DELETE /products/101
```

Consult the generated OpenAPI documentation for the exact response schemas and status codes exposed by the current application.

## Validation and database integrity

The API uses Pydantic to validate incoming request data. The SQLAlchemy Product model also defines database-level constraints for:

- `price > 0`
- `quantity >= 0`

Application-level validation provides useful client feedback. Database constraints provide a second layer of protection for persisted data.

The application handles common cases such as missing product records and database integrity conflicts. Database transactions should be rolled back after a failed commit before the session is reused.

## Testing

Run the complete test suite:

```powershell
python -m pytest tests/ -v
```

Run tests with coverage:

```powershell
python -m pytest --cov=app --cov-report=term-missing -v
```

Generate an HTML coverage report:

```powershell
python -m pytest --cov=app --cov-report=html
```

Then open `htmlcov/index.html` in a browser.

The project reached **100% application code coverage** in the reported test run. Coverage measures which code was executed by tests; it does not by itself prove that every possible behavior or production failure has been tested.

## Configuration and security notes

- Keep `.env` out of Git. Commit `.env.example` with placeholder values only.
- Never hard-code database passwords, API keys, or other secrets.
- Use a dedicated database user with only the permissions the application needs.
- Do not expose PostgreSQL publicly unless there is a deliberate, secured deployment design.
- Use database migrations for controlled schema changes as the project grows.
- Use a production ASGI deployment configuration rather than `--reload`.
- Add authentication, authorization, rate limiting, and operational monitoring before exposing a production service.

## Current scope and possible next improvements

The current project focuses on product CRUD, validation, database persistence, filtering, pagination, dependency injection, and automated testing.

Possible next steps:

1. Add Alembic database migrations.
2. Introduce a service layer if business logic grows beyond the router.
3. Add authentication and role-based authorization.
4. Add structured application logging and request correlation IDs.
5. Add middleware for request timing and CORS where required by the client application.
6. Add integration tests against a dedicated test database and a CI workflow.
7. Containerize the API and PostgreSQL setup for repeatable development and deployment.

## Development workflow

Before committing changes:

```powershell
git status
python -m pytest tests/ -v
python -m pytest --cov=app --cov-report=term-missing -v
```

After reviewing the changes:

```powershell
git add README.md requirements.txt
git commit -m "docs: add project README and organize dependencies"
git push
git status
```

Check that the working tree is clean after pushing.

## License

Add a license file and update this section before publishing the repository publicly.
