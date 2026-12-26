# Product Management API

A modular REST API built with **FastAPI, Pydantic v2, SQLAlchemy 2.x, PostgreSQL, and Redis**.

The application provides product CRUD operations, request validation, database persistence, filtering, keyword search, pagination, JWT-based authentication, role-based authorization, Redis-backed login rate limiting, Alembic database migrations, and Docker-based development infrastructure.

> **Project note:** This README consolidates the `feature/alembic-migrations` and `main` versions supplied for conflict resolution. Keep exact configuration values, commands, and route definitions synchronized with the checked-out source code.

---

## Table of Contents

- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Local Setup](#local-setup)
- [Environment Configuration](#environment-configuration)
- [Database Migrations with Alembic](#database-migrations-with-alembic)
- [Run the API](#run-the-api)
- [API Endpoints](#api-endpoints)
- [Product Filtering and Pagination](#product-filtering-and-pagination)
- [Authentication and Authorization](#authentication-and-authorization)
- [Redis and Rate Limiting](#redis-and-rate-limiting)
- [Docker Compose](#docker-compose)
- [Testing and Coverage](#testing-and-coverage)
- [Continuous Integration](#continuous-integration)
- [Security Guidance](#security-guidance)
- [Git Development Workflow](#git-development-workflow)
- [Troubleshooting](#troubleshooting)
- [Future Improvements](#future-improvements)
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

### Authentication and authorization

- User registration and login.
- Password hashing using Argon2 through `pwdlib`.
- JWT-based authentication using PyJWT.
- Short-lived access tokens.
- Refresh-token workflow with token rotation.
- Logout endpoint.
- Role-based access control (RBAC).
- Protected product endpoints.
- Admin authorization for product write operations.

### Redis integration

- Redis-backed login rate limiting.
- Separate Redis service in the Docker Compose environment.
- Configurable Redis connection through environment variables.

### Infrastructure and development

- Dockerized FastAPI application.
- Docker Compose configuration for API, PostgreSQL, and Redis.
- PostgreSQL, Redis, and API health checks (as configured in Compose).
- Persistent PostgreSQL storage using Docker volumes.
- Environment-based application configuration.
- Automated tests using pytest.
- GitHub Actions workflows for repository automation.

---

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python (use the version specified by the active dependency configuration) |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic v2 |
| ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| PostgreSQL driver | Psycopg 3 |
| Database migrations | Alembic |
| Authentication | JWT / PyJWT |
| Password hashing | `pwdlib` / Argon2 |
| Cache and rate limiting | Redis |
| Environment configuration | `python-dotenv` |
| Testing | pytest, pytest-cov, HTTPX; fakeredis where configured |
| Containerization | Docker |
| Local multi-service runtime | Docker Compose |
| CI | GitHub Actions |

Exact dependency versions are maintained in the project's dependency files. Install dependencies using the method defined by the active branch.

---

## Project Structure

The following tree combines the application and infrastructure modules represented in the supplied branch versions. Retain any additional files present in the repository.

```text
fastapi_product_management/
│
├── app/
│   ├── main.py
│   ├── config.py
│   │
│   ├── database/
│   │   ├── base.py
│   │   └── connection.py
│   │
│   ├── dependencies/
│   │   ├── database.py
│   │   ├── product.py
│   │   └── auth.py
│   │
│   ├── models/
│   │   ├── product.py
│   │   └── user.py
│   │
│   ├── routers/
│   │   ├── product.py
│   │   └── auth.py
│   │
│   └── schemas/
│       ├── product.py
│       └── user.py
│
├── migrations/
│   ├── versions/
│   │   └── <revision>_create_products_table.py
│   ├── env.py
│   ├── README
│   └── script.py.mako
│
├── tests/
│
├── .github/
│   └── workflows/
│
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env.example
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

Some branches may not contain every listed file, and additional files may exist. Use the actual repository tree as the source of truth.

### Main module responsibilities

| Module | Responsibility |
|---|---|
| `app/main.py` | Creates the FastAPI application and registers routers and middleware. |
| `app/config.py` | Loads application configuration, where used. |
| `app/routers/product.py` | Defines product CRUD endpoints. |
| `app/routers/auth.py` | Defines authentication endpoints. |
| `app/schemas/` | Defines Pydantic request and response schemas. |
| `app/models/` | Defines SQLAlchemy ORM models. |
| `app/database/base.py` | Defines the declarative base used by ORM models. |
| `app/database/connection.py` | Configures the SQLAlchemy engine and session factory. |
| `app/dependencies/database.py` | Provides database-session dependency logic. |
| `app/dependencies/product.py` | Provides reusable product filters and dependencies. |
| `app/dependencies/auth.py` | Provides authentication and authorization dependencies, where implemented. |
| `migrations/env.py` | Connects Alembic to application metadata and the configured database. |
| `migrations/versions/` | Stores version-controlled schema migration scripts. |
| `alembic.ini` | Contains Alembic configuration. |
| `tests/` | Contains automated tests. |
| `Dockerfile` | Defines the API container image. |
| `docker-compose.yml` | Configures the API, PostgreSQL, and Redis services. |

---

## Architecture

### Application request flow

```text
                         Client
                           |
                           v
                    Uvicorn (ASGI)
                           |
                           v
                  FastAPI Application
                           |
                +----------+----------+
                |                     |
                v                     v
           Auth Router           Product Router
                |                     |
                v                     v
        Authentication          JWT Authentication
                |                     |
                v                     v
        Redis Rate Limit         RBAC Authorization
                |                     |
                |                     v
                |               Product Operations
                |                     |
                +----------+----------+
                           |
                           v
                     SQLAlchemy ORM
                           |
                           v
                       PostgreSQL
```

Pydantic schemas and SQLAlchemy models have different responsibilities: schemas validate and serialize API data, while ORM models represent persisted database records.

### Docker Compose architecture

```text
                 Docker Compose Network
                           |
             +-------------+-------------+
             |             |             |
             v             v             v
         FastAPI        PostgreSQL      Redis
        Container       Container     Container
             |             |             |
             +-------------+-------------+
                           |
                        API Client
```

Within the Compose network, service-to-service connections commonly use the Compose service names and container ports. The exact service names and host port mappings must match `docker-compose.yml`.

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

For local development:

- Python version supported by the active dependency configuration.
- PostgreSQL server.
- Git.
- Redis, when running features that depend on Redis.
- Docker Desktop and Docker Compose, when using the container workflow.

Verify installed tools in PowerShell:

```powershell
python --version
git --version
psql --version
docker --version
docker compose version
```

---

## Local Setup

### 1. Clone the repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd fastapi_product_management
```

### 2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Upgrade pip and install dependencies

If `requirements.txt` is the active dependency source:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If the active branch uses `pyproject.toml` as its authoritative dependency definition, follow the installation instructions in that file instead.

### 4. Create PostgreSQL databases

Create the databases required by the local configuration. Example names:

```sql
CREATE DATABASE product_management_db;
CREATE DATABASE product_management_test_db;
CREATE DATABASE product_management_migration_test_db;
```

Use your own PostgreSQL role and credentials. A dedicated database role with only the required permissions is preferable.

### 5. Configure the environment

Create a local `.env` file using `.env.example` as a template. Do not commit `.env`.

### 6. Start required services

Ensure PostgreSQL and Redis are running and accessible using the connection details configured for the selected environment.

### 7. Apply database migrations

For a new database, first confirm that the application is pointing to the intended database, then run:

```powershell
alembic upgrade head
```

### 8. Start the FastAPI application

```powershell
python -m uvicorn app.main:app --reload
```

---

## Environment Configuration

The application uses environment variables for database, authentication, and Redis configuration. The exact names must match the active configuration module and `.env.example`.

Example template:

```dotenv
# Application
APP_ENV=development

# Database - local development
DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_USER=your_database_user
DB_PASSWORD=replace_with_local_secret

# Separate test databases, if used by the active configuration
DB_TEST_NAME=product_management_test_db
DB_MIGRATION_TEST_NAME=product_management_migration_test_db

# JWT - use a strong random value locally
JWT_SECRET_KEY=replace_with_a_strong_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis
REDIS_URL=redis://localhost:6379/0
```

For Docker Compose, the API container may use internal service hostnames, for example:

```dotenv
DB_HOST=db
DB_PORT=5432
REDIS_URL=redis://redis:6379/0
```

The actual service names and variable names must be confirmed from `docker-compose.yml` and the application configuration.

### Supported database environments

The Alembic migration branch supports the following database-selection behavior:

| `APP_ENV` | Database selected |
|---|---|
| `development` | `DB_NAME` |
| `test` | `DB_TEST_NAME` |
| `testing` | `DB_TEST_NAME` |
| `migration_test` | `DB_MIGRATION_TEST_NAME` |
| Any other value | Configuration validation fails |

The migration-test environment is intended for validating Alembic upgrade and downgrade operations against a disposable database. Do not point it at a database containing data you need to preserve.

**Secrets guidance:** Keep real credentials in `.env` or an approved secrets manager. Commit `.env.example` with placeholders only. Never commit JWT signing keys, database passwords, or Redis credentials.

---

## Database Migrations with Alembic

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

Expected database name:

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

Start the local development server:

```powershell
python -m uvicorn app.main:app --reload
```

After startup, access the API documentation:

| Resource | URL |
|---|---|
| Root endpoint | `http://127.0.0.1:8000/` |
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| OpenAPI schema | `http://127.0.0.1:8000/openapi.json` |

Use Swagger UI to explore and execute endpoints interactively. The running application's OpenAPI schema is the authoritative source for exact routes, request schemas, response schemas, and status codes.

---

## API Endpoints

The following routes reflect the route patterns represented in the supplied README versions. Confirm the registered router prefixes and exact paths in the running application's OpenAPI schema.

### Authentication endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/auth/register` | Register a new user. |
| `POST` | `/auth/login` | Authenticate a user and issue tokens. |
| `POST` | `/auth/refresh` | Refresh authentication tokens. |
| `POST` | `/auth/logout` | Log out through the application's refresh-token handling. |

### Product endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/products/` | Create a product. |
| `GET` | `/products/` | List products with filters and pagination. |
| `GET` | `/products/{product_id}` | Retrieve a product by ID. |
| `PUT` | `/products/{product_id}` | Replace editable product fields. |
| `PATCH` | `/products/{product_id}` | Partially update a product. |
| `DELETE` | `/products/{product_id}` | Delete a product by ID. |

### Example: create a product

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

### Example: retrieve a product

```http
GET /products/1
```

### Example: update a product

```http
PUT /products/1
Content-Type: application/json
```

```json
{
  "name": "Wireless Mouse Pro",
  "price": 999.00,
  "quantity": 30
}
```

PUT is intended for a full update of editable fields. PATCH is intended for a partial update. Confirm the exact required fields in the corresponding Pydantic schemas.

---

## Product Filtering and Pagination

The product listing endpoint supports these query parameters:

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

The price filter validates positive prices and should ensure that the minimum price does not exceed the maximum price. Confirm exact parameter validation in the current dependency and route definitions.

---

## Authentication and Authorization

The application includes JWT-based authentication and role-based access control (RBAC).

### Authentication workflow

```text
             User
              |
              v
        Register / Login
              |
              v
       Validate Credentials
              |
              v
       Verify Argon2 Password
              |
              v
       Generate JWT Tokens
              |
        +-----+------+
        |            |
        v            v
   Access Token  Refresh Token
        |            |
        v            v
  Protected API   Token Refresh
        |
        v
   Validate JWT
        |
        v
 Check Authorization
        |
        v
 Execute API Request
```

### Password security

Passwords are hashed using Argon2 through `pwdlib`. Plain-text passwords should never be stored in the database.

### Access tokens

- Used to authenticate requests to protected endpoints.
- Configured with a short expiration period.
- Sent using the HTTP Bearer authentication scheme.

Example:

```http
Authorization: Bearer <access_token>
```

### Refresh tokens

- Used to obtain a new access token.
- Support refresh-token rotation in the described implementation.
- Have a separate expiration period from access tokens.

### Logout

The logout endpoint handles refresh-token invalidation according to the application's implementation. Access tokens are stateless and may remain valid until their configured expiration unless additional revocation controls are implemented.

### Role-based access control

Authentication verifies who the user is. Authorization determines which operations that user is allowed to perform.

The supplied README version describes authenticated access to protected product operations and admin authorization for product write operations. Verify the current permission dependencies and role definitions before relying on this as a formal permission matrix.

Do not commit JWT signing secrets or credentials. Store them in environment variables or an approved secrets manager.

---

## Redis and Rate Limiting

Redis is integrated into the authentication workflow to support login rate limiting.

```text
        Login Request
             |
             v
        Redis Check
             |
        +----+------+
        |           |
        v           v
    Limit OK    Limit Exceeded
        |           |
        v           v
  Validate User  Reject Request
        |
        v
  Authenticate
```

For a Docker Compose network, the API may connect to Redis through the internal service address:

```text
redis://redis:6379/0
```

The actual Redis URL variable, rate-limit thresholds, and endpoint policies should be taken from the checked-out source configuration rather than guessed.

Before deployment:

- Verify Redis connectivity.
- Define the intended rate-limit policy and scope.
- Decide how limits behave across multiple application workers or instances.
- Ensure Redis failures are handled deliberately.
- Avoid exposing Redis directly to untrusted networks.

---

## Docker Compose

The repository includes Docker support. The Compose configuration is intended to run the API, PostgreSQL, and Redis services together.

Review `Dockerfile` and `docker-compose.yml` for the authoritative service names, host port mappings, volumes, environment variables, health checks, and startup commands.

### Build and start containers

```powershell
docker compose up --build -d
```

### Check running containers

```powershell
docker compose ps
```

### View application logs

```powershell
docker compose logs -f api
```

PostgreSQL logs:

```powershell
docker compose logs -f db
```

Redis logs:

```powershell
docker compose logs -f redis
```

### Verify PostgreSQL

```powershell
docker compose exec db pg_isready
```

### Verify Redis

```powershell
docker compose exec redis redis-cli ping
```

Expected Redis response:

```text
PONG
```

### Verify the API

Open:

```text
http://localhost:8000/
```

Swagger documentation:

```text
http://localhost:8000/docs
```

### Stop containers

```powershell
docker compose down
```

To remove containers and associated named volumes:

```powershell
docker compose down -v
```

> **Warning:** The `-v` option removes persistent Docker volumes, including PostgreSQL data stored in them. Use it only when you intentionally want to delete that data.

---

## Testing and Coverage

Run the test suite:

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

Open the generated report:

```text
htmlcov/index.html
```

The project previously reported a test run with 100% application code coverage. Coverage measures which code was executed by tests; it does not by itself prove that every possible behavior or production failure has been tested. Re-run the current test suite before publishing a coverage claim.

### Testing recommendations

- Use a dedicated test database.
- Keep test data isolated from development data.
- Verify that tests clean up or roll back database changes.
- Include integration tests for database constraints and migration behavior.
- Test authentication and authorization boundaries, including unauthorized and forbidden requests.
- Isolate external services where appropriate while retaining integration tests for critical connectivity.

---

## Continuous Integration

The repository includes GitHub Actions workflow files. Review `.github/workflows/` to confirm the exact triggers, services, environment variables, and commands configured on the current branch.

A useful local pre-push validation sequence is:

```powershell
python -m compileall -q app migrations
python -m pytest tests/ -v
git diff --check
```

If CI fails, inspect the failing job and reproduce the failure locally before changing application code. Keep CI credentials and secrets in GitHub Actions secrets rather than committing them to the repository.

---

## Security Guidance

- Keep `.env` out of Git. Commit `.env.example` with placeholder values only.
- Never hard-code database passwords, JWT secrets, API keys, or other credentials.
- Use a dedicated database role with only the permissions the application needs.
- Keep PostgreSQL and Redis private to the application network unless there is a deliberate, secured deployment design.
- Use Alembic migrations for controlled schema changes.
- Review migration scripts before applying them to shared or production databases.
- Back up databases before production migrations.
- Use a production ASGI deployment configuration rather than `--reload`.
- Configure HTTPS at the deployment boundary.
- Apply authentication, authorization, rate limiting, logging, monitoring, and secret rotation appropriate to the deployment.
- Avoid logging passwords, access tokens, or other sensitive data.
- Define health checks and graceful shutdown behavior for deployed services.

---

## Git Development Workflow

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

Check that the password in the local `.env` matches the password accepted by PostgreSQL. Also verify that the application is loading the intended environment file and database user.

You can test a PostgreSQL connection with the installed `psql.exe`:

```powershell
psql -U postgres -h 127.0.0.1 -p 5432 -d product_management_db
```

If `psql` is not on PATH, invoke it using its full installation path. Do not print or share passwords in terminal output or chat.

### `psql` is not recognized

If PostgreSQL's `bin` directory is not on `PATH`, invoke `psql.exe` using its full installation path or configure PATH using your Windows environment-variable settings.

### Alembic connects to the wrong database

Check the environment and resolved SQLAlchemy database name:

```powershell
Write-Output "APP_ENV: $env:APP_ENV"
Write-Output "DB_NAME override: $env:DB_NAME"

python -c "from app.database.connection import engine; print(engine.url.database)"
```

Verify the result before running any migration. Use `migration_test` and the dedicated migration-test database for destructive migration validation.

### Alembic reports that a table already exists

Do not immediately drop the table or rerun the migration. Inspect the existing schema and `alembic_version` first. If the schema was created outside Alembic, compare it carefully with the migration before considering `alembic stamp`.

### Redis connection failure

- Confirm Redis is running.
- Confirm the configured host and port.
- Confirm the application is loading the intended environment values.
- Check connection timeouts and logs.
- Verify the configured fallback behavior when Redis is unavailable.

### Docker services are unhealthy

```powershell
docker compose ps
docker compose logs api
docker compose logs db
docker compose logs redis
```

Check environment variables, health-check commands, service dependencies, and persistent-volume state in the Compose configuration.

---

## Future Improvements

Potential areas for further development include:

1. Expand integration and migration tests across supported PostgreSQL versions.
2. Add structured application logging and request correlation IDs.
3. Add observability dashboards, metrics, and tracing.
4. Improve deployment automation and environment-specific configuration.
5. Add backup and restore procedures for production databases.
6. Add API versioning and a documented deprecation strategy.
7. Add performance testing for database queries and rate-limiting behavior.
8. Add automated migration validation to CI if it is not already configured.
9. Document the exact production deployment and rollback process.

---

## License

Add a license file and update this section before publishing the repository publicly.
