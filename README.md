# Product Management API

A modular REST API built with **FastAPI**, **Pydantic v2**, **SQLAlchemy 2.x**, and **PostgreSQL**. The project demonstrates backend engineering practices including product CRUD operations, request validation, database persistence, schema migrations, authentication and role-based access control, automated testing, and CI/CD.

> **Project status:** The repository includes product management APIs, PostgreSQL persistence, Alembic migrations, JWT-based authentication and RBAC, Docker support, Redis-related rate-limiting infrastructure, and GitHub Actions workflows. Check the current branch's source files and configuration for exact runtime settings.

---

## Table of contents

- [Features](#features)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Architecture and request flow](#architecture-and-request-flow)
- [Prerequisites](#prerequisites)
- [Local setup](#local-setup)
- [Environment configuration](#environment-configuration)
- [Database management with Alembic](#database-management-with-alembic)
- [Run the API](#run-the-api)
- [API endpoints](#api-endpoints)
- [Product query parameters](#product-query-parameters)
- [Authentication and authorization](#authentication-and-authorization)
- [Redis and rate limiting](#redis-and-rate-limiting)
- [Docker](#docker)
- [Testing and coverage](#testing-and-coverage)
- [Continuous integration](#continuous-integration)
- [Security guidance](#security-guidance)
- [Git development workflow](#git-development-workflow)
- [Troubleshooting](#troubleshooting)
- [Future improvements](#future-improvements)
- [License](#license)

---

## Features

### Product management
- Create, retrieve, update, partially update, and delete products.
- Validate request and response data with Pydantic.
- Persist product records in PostgreSQL through SQLAlchemy ORM.
- Filter products by minimum and maximum price.
- Search product names using case-insensitive matching (`ilike`).
- Paginate product listings using `skip` and `limit`.
- Enforce database constraints for valid prices and quantities.
- Handle missing records and database integrity errors.

### Database and migrations
- Use SQLAlchemy 2.x declarative models and typed mappings.
- Manage schema changes through Alembic revision files.
- Support migration upgrade and downgrade operations.
- Use a PostgreSQL sequence for product identifiers.
- Separate development, automated-test, and migration-test database configuration.

### Application engineering
- Organize the application into routers, schemas, models, dependencies, and database modules.
- Use FastAPI dependency injection for reusable dependencies and database sessions.
- Include JWT-based authentication and role-based authorization (RBAC).
- Include Redis-related infrastructure for rate limiting.
- Provide Docker support for repeatable environments.
- Run automated tests with pytest and FastAPI's `TestClient`.
- Use GitHub Actions for continuous integration.

---

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| PostgreSQL driver | Psycopg 3 |
| Database migrations | Alembic |
| Environment configuration | python-dotenv |
| Authentication | JWT-based authentication |
| Authorization | Role-based access control (RBAC) |
| Rate-limiting infrastructure | Redis |
| Testing | pytest, pytest-cov, HTTPX |
| Containerization | Docker |
| CI/CD | GitHub Actions |

Exact dependency versions are maintained in the project's dependency files. Install from the dependency file used by your current branch.

---

## Project structure

The following is a logical overview. Some files or folders may differ between branches as features evolve.

```text
fastapi_product_management/
│
├── app/
│   ├── main.py
│   ├── database/
│   │   ├── base.py
│   │   └── connection.py
│   ├── dependencies/
│   │   ├── database.py
│   │   └── product.py
│   ├── models/
│   │   └── product.py
│   ├── routers/
│   │   └── product.py
│   └── schemas/
│       └── product.py
│
├── migrations/
│   ├── versions/
│   │   └── <revision>_create_products_table.py
│   ├── env.py
│   ├── README
│   └── script.py.mako
│
├── tests/
├── alembic.ini
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

### Main module responsibilities

| Module | Responsibility |
|---|---|
| `app/main.py` | Creates the FastAPI application and registers routers and middleware. |
| `app/routers/` | Defines HTTP endpoints and coordinates request handling. |
| `app/schemas/` | Defines Pydantic request and response schemas. |
| `app/models/` | Defines SQLAlchemy ORM models and database constraints. |
| `app/database/base.py` | Defines the declarative base used by ORM models. |
| `app/database/connection.py` | Loads database configuration and creates the SQLAlchemy engine and session factory. |
| `app/dependencies/database.py` | Provides database-session dependency logic. |
| `app/dependencies/product.py` | Provides reusable product filters and product-related dependencies. |
| `migrations/env.py` | Connects Alembic to application metadata and the configured database engine. |
| `migrations/versions/` | Stores version-controlled schema migration scripts. |
| `alembic.ini` | Contains Alembic configuration, including the migration script location. |
| `tests/` | Contains automated tests for application behavior. |
| `.env.example` | Documents environment-variable names with non-secret placeholder values. |

Authentication, authorization, Redis, and deployment modules may be organized in additional files in the current branch. Keep this tree synchronized with the actual repository.

---

## Architecture and request flow

### Product API request flow

```text
Client
  |
  v
Uvicorn (ASGI server)
  |
  v
FastAPI application
  |
  +----> Middleware / authentication checks
  |
  v
Product router
  |
  +----> Request validation (Pydantic)
  |
  +----> Dependencies (authorization / filters / DB session)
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

### Database migration flow

```text
SQLAlchemy model changes
          |
          v
Alembic revision generation
          |
          v
Review migration script
          |
          v
alembic upgrade head
          |
          v
PostgreSQL schema updated
          |
          v
Verify revision and schema
```

---

## Prerequisites

Install the following before running the application:

- Python version supported by the dependency set in your branch.
- PostgreSQL server.
- Git.
- Redis, if running features that depend on Redis.
- Docker Desktop, if using the container workflow.

Check installed versions in PowerShell:

```powershell
python --version
git --version
psql --version
docker --version
```

If `psql` is not on your Windows `PATH`, use the full path to `psql.exe` from your PostgreSQL installation.

---

## Local setup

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

### 3. Upgrade pip and install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If `pyproject.toml` is the authoritative dependency definition on your branch, follow that file's installation instructions instead.

### 4. Create PostgreSQL databases

Create the databases required by your local configuration. For example:

```sql
CREATE DATABASE product_management_db;
CREATE DATABASE product_management_test_db;
CREATE DATABASE product_management_migration_test_db;
```

Use a dedicated PostgreSQL role with only the permissions required by the application. Database names can be changed through environment variables.

### 5. Configure environment variables

Create a local `.env` file in the project root. Do not commit this file.

```dotenv
APP_ENV=development

DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_TEST_NAME=product_management_test_db
DB_MIGRATION_TEST_NAME=product_management_migration_test_db

DB_USER=postgres
DB_PASSWORD=your_local_postgres_password
```

Use your own PostgreSQL credentials. Do not put real credentials, tokens, or other secrets in this README or in `.env.example`.

The committed `.env.example` should contain placeholders only:

```dotenv
APP_ENV=development

DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_TEST_NAME=product_management_test_db
DB_MIGRATION_TEST_NAME=product_management_migration_test_db

DB_USER=postgres
DB_PASSWORD=change_me
```

### Supported database environments

| `APP_ENV` | Database selected |
|---|---|
| `development` | `DB_NAME` |
| `test` | `DB_TEST_NAME` |
| `testing` | `DB_TEST_NAME` |
| `migration_test` | `DB_MIGRATION_TEST_NAME` |
| Any other value | Configuration validation fails |

The migration-test environment is intended for validating Alembic upgrade and downgrade operations against a disposable database. Do not point it at a database containing data you need to preserve.

---

## Database management with Alembic

Alembic versions database schema changes. The migration environment imports the SQLAlchemy metadata so migration operations can be generated and applied consistently.

### Migration components

- `alembic.ini` defines the Alembic script location and configuration.
- `migrations/env.py` loads the application engine and `Base.metadata`.
- `migrations/versions/` stores individual migration revisions.
- The initial products-table migration creates the `products` table and its PostgreSQL sequence.
- The migration defines database constraints for positive product prices and non-negative quantities.

### Initial products migration

The initial migration creates the following table:

| Column | PostgreSQL type | Rules |
|---|---|---|
| `product_id` | `INTEGER` | Primary key; generated by PostgreSQL sequence |
| `name` | `VARCHAR(150)` | `NOT NULL` |
| `price` | `NUMERIC(10, 2)` | `NOT NULL`; greater than zero |
| `quantity` | `INTEGER` | `NOT NULL`; greater than or equal to zero |

The product identifier uses `products_product_id_seq`. The migration associates the sequence with `products.product_id`, so PostgreSQL manages the sequence with its owning table.

### Common Alembic commands

Run commands from the project root with the virtual environment activated.

```powershell
# Show migration history
alembic history

# Show the current database revision
alembic current

# Generate a revision from model metadata differences
alembic revision --autogenerate -m "describe_schema_change"

# Create an empty revision for a manually written migration
alembic revision -m "describe_schema_change"

# Apply all pending migrations
alembic upgrade head

# Upgrade one revision
alembic upgrade +1

# Roll back one revision
alembic downgrade -1

# Roll back all revisions
alembic downgrade base
```

**Review every autogenerated migration before applying it.** Autogeneration is a starting point, not a substitute for reviewing table operations, constraints, indexes, defaults, data migrations, and downgrade behavior.

### Safe migration-testing workflow

Use the dedicated migration-test database for destructive migration tests.

```powershell
$env:APP_ENV = "migration_test"
```

Verify the application selects the intended database:

```powershell
python -c "from app.database.connection import engine; print(engine.url.database)"
```

Expected:

```text
product_management_migration_test_db
```

Apply and inspect the migration:

```powershell
alembic upgrade head
alembic current
```

Verify the schema in PostgreSQL:

```sql
\dt
\d products
SELECT * FROM alembic_version;
SELECT last_value, is_called FROM products_product_id_seq;
```

Test automatic identifier generation:

```sql
INSERT INTO products (name, price, quantity)
VALUES ('Migration Test Product', 99.99, 5)
RETURNING *;
```

For a disposable migration-test database, test downgrade and re-upgrade:

```powershell
alembic downgrade base
alembic upgrade head
alembic current
```

After downgrade, verify that the intended table and owned sequence have been removed. After re-upgrade, verify that the table, constraints, sequence, and Alembic revision are present again.

> **Warning:** `alembic downgrade base` can remove schema objects and data. Never run it against a development or production database containing data you need to keep.

### Existing databases

If a database already has tables created outside Alembic, do not blindly run the initial migration against it. Inspect and compare its schema with the migration first. `alembic stamp head` records a revision without executing the migration; use it only when the existing schema has been independently verified to match that revision.

---

## Run the API

From the project root, with the virtual environment activated:

```powershell
python -m uvicorn app.main:app --reload
```

The development server will normally be available at:

| Resource | URL |
|---|---|
| Root endpoint | `http://127.0.0.1:8000/` |
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| OpenAPI schema | `http://127.0.0.1:8000/openapi.json` |

Use `/docs` to explore and execute API endpoints interactively. The exact endpoints and security requirements are defined by the running application.

---

## API endpoints

The product router exposes these CRUD operations:

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/products/` | Creates a product. |
| `GET` | `/products/` | Lists products; supports filters and pagination. |
| `GET` | `/products/{product_id}` | Retrieves one product by ID. |
| `PUT` | `/products/{product_id}` | Replaces the editable product fields. |
| `PATCH` | `/products/{product_id}` | Partially updates supplied product fields. |
| `DELETE` | `/products/{product_id}` | Deletes a product by ID. |

The application may also expose a root/status endpoint and additional authentication endpoints. Use generated OpenAPI documentation for the authoritative route list, request schemas, response schemas, and status codes.

### Create a product

```http
POST /products/
Content-Type: application/json
```

```json
{
  "name": "Wireless Mouse",
  "price": 799.00,
  "quantity": 25
}
```

The database generates `product_id` using the PostgreSQL sequence. The API request schema should not require the client to choose a database-generated identifier when creating a product.

### List products

```http
GET /products/?skip=0&limit=10
```

### Retrieve a product

```http
GET /products/101
```

### Replace a product (PUT)

PUT performs a full update of the editable product fields. Supply all required fields in the request body.

```http
PUT /products/101
Content-Type: application/json
```

```json
{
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

### Delete a product

```http
DELETE /products/101
```

---

## Product query parameters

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

---

## Authentication and authorization

The repository includes JWT-based authentication and role-based access control (RBAC).

At a high level:

- Authentication establishes the identity of the caller.
- A JWT carries signed authentication claims.
- Authorization checks whether the authenticated caller has permission to perform a protected operation.
- RBAC associates permissions with application roles.

For implementation-specific details, inspect the authentication and authorization modules and generated OpenAPI documentation in your current branch. Confirm token expiry, signing algorithm, secret management, available roles, and protected routes from the application configuration. Do not assume development defaults are suitable for production.

Do not commit JWT signing secrets or credentials. Store them in environment variables or an approved secrets manager.

---

## Redis and rate limiting

The project includes Redis-related infrastructure for rate limiting and connection verification.

Redis must be available when the application path being exercised depends on it. Configure the Redis connection using the environment-variable names defined by the current application configuration and `.env.example`.

Before deployment:

- Verify Redis connectivity.
- Define the intended rate-limit policy and scope.
- Decide how limits behave across multiple application workers or instances.
- Ensure Redis failures are handled deliberately.
- Avoid exposing Redis directly to untrusted networks.

The exact Redis URL variable, rate-limit thresholds, and endpoint policies should be taken from the checked-out source configuration rather than guessed.

---

## Docker

The repository includes Docker support. Use the Dockerfile and Compose configuration present in your branch as the source of truth for service names, ports, environment variables, volumes, and startup commands.

Typical commands:

```powershell
# Build an image (adjust the image name if needed)
docker build -t product-management-api .

# View running containers
docker ps

# View container logs
docker logs <container_name>
```

If a Compose file is present:

```powershell
docker compose config
docker compose up --build
docker compose down
```

Review the Compose file before running it. Verify database volumes, environment variables, exposed ports, and whether the command starts migrations. Do not remove persistent volumes unless you intentionally want to delete stored database data.

---

## Testing and coverage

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

The project previously achieved **100% application code coverage** in a reported test run. Coverage measures which code was executed by tests; it does not by itself prove that every possible behavior or production failure has been tested.

For reliable testing:

- Use a dedicated test database.
- Keep test data isolated from development data.
- Verify that tests clean up or roll back database changes.
- Include integration tests for database constraints and migration behavior.
- Test authentication and authorization boundaries, including unauthorized and forbidden requests.
- Isolate external services where appropriate while retaining integration tests for critical service connectivity.

---

## Continuous integration

The repository includes GitHub Actions workflows for automated checks on feature branches.

Review the workflow files in `.github/workflows/` to confirm exact triggers, services, environment variables, and commands. CI should be a required validation step before merging.

A typical local pre-push validation sequence:

```powershell
python -m compileall -q app migrations
python -m pytest tests/ -v
git diff --check
```

If CI fails, inspect the failing job and reproduce the failure locally before changing application code. Keep CI credentials and secrets in GitHub Actions secrets rather than committing them to the repository.

---

## Security guidance

- Keep `.env` out of Git. Commit `.env.example` with placeholder values only.
- Never hard-code database passwords, JWT secrets, API keys, or other credentials.
- Use a dedicated database role with only the permissions the application needs.
- Keep PostgreSQL and Redis private to the application network unless there is a deliberate, secured deployment design.
- Use Alembic migrations for controlled schema changes.
- Review migration scripts before applying them to shared or production databases.
- Back up databases before production migrations.
- Use a production ASGI deployment configuration rather than `--reload`.
- Configure HTTPS at the deployment boundary.
- Apply appropriate authentication, authorization, rate limiting, logging, monitoring, and secret rotation.
- Avoid logging passwords, access tokens, or other sensitive data.
- Define health checks and graceful shutdown behavior for deployed services.

---

## Git development workflow

Use feature branches and keep changes focused.

```powershell
# Confirm the current branch
git branch --show-current

# Inspect working tree changes
git status

# Fetch remote updates
git fetch origin

# Review commits on main that are not in your branch
git log --oneline HEAD..origin/main
```

After completing a feature:

```powershell
# Run validation
python -m compileall -q app migrations
python -m pytest tests/ -v
git diff --check

# Review changes
git status
git diff

# Stage only intended files
git add <files>

# Review staged changes
git diff --cached --check
git diff --cached --stat

# Commit and push
git commit -m "type: describe the change"
git push origin <feature-branch>

# Verify
git status
git branch -vv
```

Before opening or updating a pull request:

1. Confirm the working tree is clean.
2. Fetch the latest remote branches.
3. Integrate the latest `main` according to the team's branch policy.
4. Resolve conflicts and rerun tests.
5. Confirm GitHub Actions checks pass.
6. Request review through a pull request.

---

## Troubleshooting

### PostgreSQL password authentication failed

Check that the password in the local `.env` matches the password accepted by PostgreSQL. Do not print or share the password in terminal output or chat.

You can verify the PostgreSQL connection directly:

```powershell
& "C:\Program Files\PostgreSQL\18\bin\psql.exe" -U postgres -h 127.0.0.1 -p 5432 -d product_management_db
```

Adjust the executable path, username, host, port, and database to match your installation.

### Alembic connects to the wrong database

Check the environment and resolved SQLAlchemy database name:

```powershell
Write-Output "APP_ENV: $env:APP_ENV"
Write-Output "DB_NAME override: $env:DB_NAME"

python -c "from app.database.connection import engine; print(engine.url.database)"
```

Verify the result before running any migration. Use `migration_test` and the dedicated migration-test database for destructive migration validation.

### `psql` is not recognized

If PostgreSQL's `bin` directory is not on `PATH`, invoke `psql.exe` using its full installation path, as shown above.

### Alembic reports that a table already exists

Do not immediately drop the table or rerun the migration. Inspect the existing schema and `alembic_version` first. If the schema was created outside Alembic, compare it carefully with the migration before considering `alembic stamp`.

---

## Future improvements

Potential areas for further development include:

1. Expand integration and migration tests across supported PostgreSQL versions.
2. Add structured application logging and request correlation IDs.
3. Add observability dashboards, metrics, and tracing.
4. Improve deployment automation and environment-specific configuration.
5. Add backup and restore procedures for production databases.
6. Add API versioning and a documented deprecation strategy.
7. Add performance testing for database queries and rate-limiting behavior.

---

## License

Add a license file and update this section before publishing the repository publicly.
