# Product Management API
## Technical Project Documentation

**Document type:** Software Engineering Technical Documentation  
**Project:** FastAPI Product Management API  
**Documentation status:** Project-level documentation based on the implementation details currently available  
**Last updated:** 26 December 2026

---

## Document Control

| Field | Details |
|---|---|
| Project name | Product Management API |
| Primary purpose | Manage product records through a RESTful API |
| Backend framework | FastAPI |
| Language | Python |
| Data store | PostgreSQL |
| ORM | SQLAlchemy 2.x |
| Data validation | Pydantic v2 |
| Database migrations | Alembic |
| Testing | pytest |
| Authentication and authorization | JWT-based authentication and RBAC are included in the project |
| Caching / rate limiting | Redis connectivity and rate-limiting work are included in the project |
| Containerization | Docker support is included in the project |
| CI | GitHub Actions workflow is included in the project |

> **Implementation note:** This document describes the features and architecture established in the project work to date. Exact route paths, JWT claims, role names, Redis key strategy, environment-variable names, Docker Compose services, and CI job details must be checked against the current source code before this document is treated as a complete API contract. They are intentionally not invented here.

---

# 1. Executive Summary

The Product Management API is a backend application built with FastAPI and PostgreSQL. It exposes REST endpoints for creating, retrieving, updating, filtering, and deleting product records.

The application uses SQLAlchemy for database access and Pydantic models for request validation and response serialization. Alembic manages database schema changes through version-controlled migrations. Automated tests are written with pytest.

The project has also been extended with security and operational capabilities, including JWT authentication, role-based access control (RBAC), Redis-related rate-limiting work, Docker support, and GitHub Actions CI.

The project is structured to demonstrate a maintainable backend engineering workflow: separation of concerns, database integrity, environment-specific configuration, automated testing, schema migrations, version control, and team-based feature development.

## 1.1 Project Objectives

- Build a maintainable RESTful product-management backend.
- Implement complete product CRUD operations.
- Validate incoming data using Pydantic.
- Persist product data in PostgreSQL using SQLAlchemy.
- Support filtering, keyword search, and pagination.
- Enforce database-level data integrity.
- Manage schema evolution using Alembic.
- Protect secured functionality with authentication and authorization.
- Include Redis-based operational capabilities where configured.
- Support containerized execution and automated CI checks.
- Establish a repeatable development, testing, and Git workflow.

## 1.2 Scope

### In scope

- Product creation, retrieval, update, and deletion.
- Product listing with filtering and pagination.
- Request and response schemas.
- PostgreSQL database integration.
- Database constraints and migrations.
- Automated tests.
- JWT authentication and RBAC capabilities.
- Redis connectivity and rate-limiting capabilities.
- Docker and CI support.

### Outside the confirmed scope of this document

The following are not specified because the exact implementation has not been inspected here:

- Frontend or user-interface implementation.
- Production hosting provider and deployment topology.
- Exact API route list for authentication and administration.
- Exact permission matrix and role names.
- Exact Redis expiration, key naming, and fallback policy.
- Production observability stack and alerting configuration.
- External payment, inventory, shipping, or supplier integrations.

---

# 2. Technology Stack

| Technology | Responsibility |
|---|---|
| Python | Application programming language |
| FastAPI | API framework and HTTP request handling |
| Pydantic v2 | Request validation and response schemas |
| SQLAlchemy 2.x | ORM and database interaction |
| PostgreSQL 18 | Relational database |
| Psycopg 3.x | PostgreSQL driver |
| Alembic | Database schema migration management |
| pytest | Automated testing |
| python-dotenv | Local environment-variable loading |
| Redis | Supporting cache / rate-limiting functionality |
| Docker | Containerization |
| Git and GitHub | Source control and collaboration |
| GitHub Actions | Continuous integration |

## 2.1 Why These Technologies?

- **FastAPI:** Provides typed request handling, dependency injection, automatic OpenAPI documentation, and asynchronous-capable API development.
- **Pydantic:** Validates external input before application logic uses it.
- **SQLAlchemy:** Separates database operations from HTTP request handling and provides ORM-based queries.
- **PostgreSQL:** Provides relational integrity, transactions, constraints, and dependable persistence.
- **Alembic:** Tracks schema changes as migration revisions rather than relying on manual production database edits.
- **pytest:** Makes application behavior repeatable and verifiable.
- **Redis:** Provides an in-memory data store suitable for low-latency supporting operations such as rate limiting.
- **Docker:** Helps standardize runtime environments.
- **GitHub Actions:** Automates repository checks so changes can be validated consistently.

---

# 3. High-Level Architecture

The API follows a layered backend architecture. An HTTP request enters through FastAPI, is validated by the relevant schema, passes through route and dependency logic, and reaches the database layer when persistence is required.

```mermaid
flowchart TD
    Client[API Client]
    API[FastAPI Application]
    Router[API Router]
    Auth[Authentication and Authorization]
    Schema[Pydantic Schemas]
    Dependency[Dependencies]
    Service[Application / Business Logic]
    ORM[SQLAlchemy ORM]
    DB[(PostgreSQL)]
    Redis[(Redis)]

    Client --> API
    API --> Router
    Router --> Auth
    Router --> Schema
    Router --> Dependency
    Dependency --> Service
    Service --> ORM
    ORM --> DB
    Service -. Supporting operations .-> Redis
    DB --> ORM
    ORM --> Service
    Service --> Router
    Router --> API
    API --> Client
```

> The diagram is a conceptual view of the responsibilities. Confirm the exact module boundaries and whether a separate service layer exists in the current repository before using it as a literal code map.

## 3.1 Main Architectural Responsibilities

| Layer | Responsibility |
|---|---|
| API / application entry point | Creates the FastAPI application and registers application components |
| Routers | Define HTTP endpoints and coordinate request handling |
| Schemas | Validate incoming payloads and define response shapes |
| Dependencies | Provide reusable request-time resources and validation logic |
| Models | Represent database tables and ORM mappings |
| Database connection | Configure SQLAlchemy engine and database access |
| Migrations | Version and apply database schema changes |
| Tests | Verify API, validation, persistence, and other implemented behavior |

## 3.2 Request Lifecycle

1. A client sends an HTTP request.
2. FastAPI matches the request to a route.
3. Request data is validated against the relevant Pydantic schema and parameter declarations.
4. Dependencies provide required resources or apply reusable filtering and validation logic.
5. Authentication and authorization checks are applied to protected operations.
6. Application logic performs the required operation.
7. SQLAlchemy communicates with PostgreSQL when database access is needed.
8. The application returns a response that FastAPI serializes.

---

# 4. Repository Structure

The following is a logical project layout based on the modules and files established during development. Treat it as a documentation map, not a guaranteed exhaustive file listing. Keep it synchronized with the actual repository.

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
│   │   └── database.py
│   │
│   ├── models/
│   │   └── product.py
│   │
│   ├── schemas/
│   │   └── product.py
│   │
│   └── routers/
│       └── products.py
│
├── migrations/
│   ├── versions/
│   │   └── e0848a3cd292_create_products_table.py
│   ├── env.py
│   ├── script.py.mako
│   └── README
│
├── tests/
│   └── ...
│
├── alembic.ini
├── .env.example
├── .gitignore
├── Dockerfile                 # if present in the current branch
├── docker-compose.yml         # if present in the current branch
├── pyproject.toml
└── README.md
```

## 4.1 Important Modules

### `app/main.py`

Application entry point. It is responsible for constructing the FastAPI application and registering the routers and other application-level components.

### `app/database/base.py`

Defines the SQLAlchemy declarative base used by ORM models. Alembic uses the model metadata associated with this base when generating or comparing migrations.

### `app/database/connection.py`

Configures database connectivity. The project uses environment-specific database selection, including a separate migration-test database.

### `app/models/product.py`

Defines the SQLAlchemy Product model and its mapping to the PostgreSQL `products` table.

### `app/schemas/product.py`

Defines Pydantic models for product input, output, creation, and update operations. The project has used schema types such as `CreateProduct`, `ProductOut`, and `ProductUpdate`.

### `app/dependencies/`

Contains reusable request dependencies. Product filtering and price-range handling have been implemented using FastAPI dependencies.

### `app/routers/`

Contains endpoint definitions. Product routes coordinate validation, dependencies, database operations, and HTTP responses.

### `migrations/`

Contains Alembic configuration and versioned migration scripts.

### `tests/`

Contains automated tests executed with pytest. The project has previously reached a passing test suite of nine tests; verify the current branch's test count and coverage before publishing a release claim.

---

# 5. Database Design

## 5.1 Products Table

The initial Alembic migration creates a PostgreSQL table named `products`.

| Column | Database type | Null allowed? | Description |
|---|---|---:|---|
| `product_id` | `INTEGER` | No | Primary key generated from a PostgreSQL sequence |
| `name` | `VARCHAR(150)` | No | Product name |
| `price` | `NUMERIC(10,2)` | No | Product price with two decimal places |
| `quantity` | `INTEGER` | No | Available product quantity |

### Constraints

| Constraint | Rule | Purpose |
|---|---|---|
| Primary key | `product_id` | Uniquely identifies each product |
| `check_product_price_positive` | `price > 0` | Prevents zero or negative prices |
| `check_product_quantity_non_negative` | `quantity >= 0` | Prevents negative inventory quantities |

The migration creates the PostgreSQL sequence `products_product_id_seq` and associates it with `products.product_id`.

## 5.2 Why Validate at Both Application and Database Levels?

Application validation provides useful, early feedback to API clients. Database constraints protect stored data even if a write is made through another application, script, or SQL session.

For example:

- Pydantic can reject a request with an invalid price before the route performs a database write.
- The database check constraint still protects the table if a client bypasses the API.

Both levels are complementary; neither should be treated as a replacement for the other.

## 5.3 Database Integrity

The database is responsible for enforcing:

- Primary-key uniqueness.
- Non-null requirements.
- Positive product prices.
- Non-negative product quantities.
- Sequence-based product identifier generation.

---

# 6. API Design

The product API implements CRUD operations and supports listing, filtering, keyword search, and pagination.

> The endpoint paths below reflect the product route patterns used during development. Confirm the registered router prefix and exact HTTP paths in the current source code and OpenAPI page before publishing them as a formal API contract.

## 6.1 CRUD Operations

| Operation | Typical HTTP method | Resource pattern | Purpose |
|---|---|---|---|
| Create product | POST | `/products` | Create a product |
| List products | GET | `/products` | Retrieve products, optionally filtered and paginated |
| Get product | GET | `/products/{product_id}` | Retrieve one product |
| Replace product | PUT | `/products/{product_id}` | Replace the product representation |
| Partially update product | PATCH | `/products/{product_id}` | Update selected product fields |
| Delete product | DELETE | `/products/{product_id}` | Delete a product |

## 6.2 Create Product

A create operation accepts the fields required by the create schema. Pydantic validates the request before the endpoint attempts persistence.

Illustrative request body:

```json
{
  "name": "Wireless Mouse",
  "price": 799.00,
  "quantity": 25
}
```

The exact required and optional fields must match the current `CreateProduct` schema.

## 6.3 Read Products

The list operation supports pagination and filtering. The project has used:

- `skip` with a default of `0` and a lower bound of `0`.
- `limit` with a default of `10`, a lower bound of `1`, and an upper bound of `100`.
- Keyword filtering using SQLAlchemy `ilike`.
- Price-range filtering through reusable dependencies.

Illustrative request:

```http
GET /products?skip=0&limit=10
```

Illustrative keyword request:

```http
GET /products?keyword=mouse
```

Illustrative price-range request:

```http
GET /products?min_price=100&max_price=1000
```

The parameter names shown in the examples must be checked against the current route and dependency definitions.

## 6.4 Pagination

Pagination limits the number of rows returned in a single response.

- `skip` identifies how many matching records to skip.
- `limit` controls the maximum number of records returned.

For example, `skip=20&limit=10` requests a page beginning after the first twenty matching records.

Pagination is important because returning every record can increase response time, memory use, and database load as the dataset grows.

## 6.5 Keyword Search

The project uses SQLAlchemy's `ilike` comparison for case-insensitive pattern matching on product names.

Conceptually:

```python
Product.name.ilike(f"%{keyword}%")
```

The exact query composition should be verified in the current router or repository implementation. For large datasets, evaluate database indexes and query plans rather than assuming substring search will remain inexpensive.

## 6.6 PUT vs PATCH

- **PUT** is conventionally used to replace a resource representation.
- **PATCH** is used to update only selected fields.

The request schemas and endpoint logic should enforce the intended distinction. A PATCH schema commonly makes updateable fields optional, while still validating any supplied values.

## 6.7 API Documentation

FastAPI normally exposes interactive OpenAPI documentation when enabled by the application configuration:

- Swagger UI: `/docs`
- ReDoc: `/redoc`
- OpenAPI schema: `/openapi.json`

Verify the actual paths and whether these endpoints are enabled in the current application.

---

# 7. Validation and Error Handling

Pydantic schemas define the shape and validation rules for API input and output. FastAPI uses these schemas to validate requests and generate API documentation.

Validation should cover:

- Required fields.
- String length limits.
- Numeric types and bounds.
- Optional fields.
- Update-specific rules.
- Response serialization.

## 7.1 Expected Error Categories

| Situation | Typical HTTP status |
|---|---:|
| Invalid request data | 422 |
| Resource not found | 404 |
| Successful resource creation | 201, if configured |
| Successful read or update | 200 |
| Successful deletion with no response body | 204, if configured |
| Unexpected server-side failure | 500 |

These are conventional status-code expectations, not a guarantee of the exact status codes currently configured on every route. Confirm the route decorators and exception handling.

## 7.2 Error-Handling Principles

- Return clear, consistent error responses.
- Do not expose database credentials, SQL connection strings, stack traces, or internal implementation details to clients.
- Use appropriate HTTP status codes.
- Keep validation errors distinct from unexpected server errors.
- Log diagnostic details on the server side without logging secrets.

---

# 8. Database Configuration and Environments

The project uses environment variables to configure database connectivity. Local development values belong in `.env`, while `.env.example` should contain safe placeholders and be committed to version control.

## 8.1 Environment Separation

The database connection logic has supported the following `APP_ENV` values:

| `APP_ENV` | Database selection |
|---|---|
| `development` | `DB_NAME` |
| `test` | `DB_TEST_NAME` |
| `testing` | `DB_TEST_NAME` |
| `migration_test` | `DB_MIGRATION_TEST_NAME` |

The exact variable names and defaults should be checked in `app/database/connection.py`.

## 8.2 Example `.env.example`

Use placeholder values only:

```dotenv
APP_ENV=development

DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_TEST_NAME=product_management_test_db
DB_MIGRATION_TEST_NAME=product_management_migration_test_db

DB_USER=postgres
DB_PASSWORD=replace_with_local_secret
```

Do not commit the real `.env` file. Do not place production credentials in source code, README files, screenshots, test fixtures, or Git history.

## 8.3 Why Separate Test Databases?

Automated tests should not modify development or production data. A dedicated test database makes test execution more predictable and reduces the risk of destructive test operations affecting real data.

Migration testing should use a separate migration-test database so schema upgrades and downgrades can be validated without changing the normal development database.

---

# 9. Database Migrations with Alembic

Alembic manages database schema evolution through migration revision files.

Instead of manually changing every database, the team records schema changes as ordered migration scripts. Each environment can then apply the same migration history.

## 9.1 Migration Architecture

```mermaid
flowchart TD
    Model[SQLAlchemy Models]
    Metadata[Base.metadata]
    Env[migrations/env.py]
    Revision[Migration Revision]
    Upgrade[alembic upgrade head]
    Database[(PostgreSQL Database)]
    Version[alembic_version table]

    Model --> Metadata
    Metadata --> Env
    Env --> Revision
    Revision --> Upgrade
    Upgrade --> Database
    Upgrade --> Version
```

## 9.2 Alembic Configuration

Important files:

- `alembic.ini`: Alembic configuration.
- `migrations/env.py`: Connects Alembic to the application metadata and database.
- `migrations/script.py.mako`: Template used to create revision scripts.
- `migrations/versions/`: Stores individual migration revisions.

The project’s `migrations/env.py` imports the SQLAlchemy `Base`, engine, and Product model so the model metadata is registered for migration operations. It also uses type comparison during autogeneration.

## 9.3 Initial Migration

The initial revision is:

`e0848a3cd292_create_products_table.py`

It creates:

- The `products` table.
- The `products_product_id_seq` sequence.
- The `product_id` primary key and sequence default.
- The `name`, `price`, and `quantity` columns.
- The positive-price and non-negative-quantity check constraints.

## 9.4 Common Alembic Commands

Check the current database revision:

```powershell
alembic current
```

Show migration history:

```powershell
alembic history
```

Create a new revision from model changes:

```powershell
alembic revision --autogenerate -m "describe schema change"
```

Review the generated revision before applying it.

Apply all pending migrations:

```powershell
alembic upgrade head
```

Move back one revision:

```powershell
alembic downgrade -1
```

Downgrade to the base revision:

```powershell
alembic downgrade base
```

## 9.5 Safe Migration Workflow

1. Update the SQLAlchemy model.
2. Generate a migration revision.
3. Read the generated migration carefully.
4. Confirm upgrade and downgrade operations are correct.
5. Apply the migration to a disposable or dedicated migration-test database.
6. Verify the resulting schema and constraints.
7. Test downgrade behavior where appropriate.
8. Run the application test suite.
9. Commit the model and migration together.

### Important warning

`alembic upgrade head` changes the target database schema. Confirm `APP_ENV` and the resolved database name before running migrations. Never test destructive migration operations against production data.

## 9.6 Migration Verification Performed

The initial migration was successfully applied to the dedicated migration-test database. The current revision was verified as `e0848a3cd292 (head)`. PostgreSQL inspection confirmed the `products` and `alembic_version` tables, the expected columns, constraints, sequence default, and migration revision record. A test insert confirmed sequence-based identifier generation. The migration was also successfully downgraded to `base`.

---

# 10. Authentication and Authorization

JWT authentication and role-based access control (RBAC) are included in the project.

## 10.1 Authentication

Authentication answers:

**Who is making this request?**

A JWT-based approach commonly involves:

1. A client submits credentials to an authentication endpoint.
2. The application validates the credentials.
3. The application issues a signed token.
4. The client sends the token with requests to protected endpoints.
5. The application validates the token before allowing access.

A common HTTP header format is:

```http
Authorization: Bearer <access_token>
```

This is a standard illustration. Confirm the actual token format, expiry policy, claims, signing algorithm, and route paths in the current implementation.

## 10.2 Authorization and RBAC

Authorization answers:

**What is this authenticated user allowed to do?**

RBAC associates permissions with roles. An endpoint can require a particular role or permission before the operation is performed.

Conceptual flow:

```mermaid
flowchart TD
    Request[Incoming Request]
    Token[Extract and Validate JWT]
    Identity[Resolve User Identity]
    Role[Check Role / Permission]
    Allowed{Authorized?}
    Operation[Execute Protected Operation]
    Denied[Return Access Denied]

    Request --> Token
    Token --> Identity
    Identity --> Role
    Role --> Allowed
    Allowed -->|Yes| Operation
    Allowed -->|No| Denied
```

## 10.3 Security Checklist

- Keep signing keys and credentials outside source control.
- Use strong, environment-specific secrets.
- Set and validate token expiration.
- Validate token signatures and relevant claims.
- Enforce authorization on the server side.
- Apply least-privilege access.
- Avoid logging tokens or passwords.
- Use HTTPS in deployed environments.
- Add tests for unauthenticated, unauthorized, and authorized requests.
- Review password hashing and credential storage implementation in the source code.

The exact roles and permission matrix are intentionally not specified here because they must match the actual implementation.

---

# 11. Redis and Rate Limiting

Redis connectivity and rate-limiting work are included in the project.

Rate limiting controls how frequently a client can make requests over a defined interval. It helps reduce accidental overload and abuse.

## 11.1 Conceptual Request Flow

```mermaid
flowchart TD
    Request[Incoming API Request]
    Key[Identify Client / Rate-Limit Key]
    Redis[(Redis)]
    Check{Request Within Limit?}
    Continue[Continue to Endpoint]
    Reject[Reject Request]

    Request --> Key
    Key --> Redis
    Redis --> Check
    Check -->|Yes| Continue
    Check -->|No| Reject
```

## 11.2 Design Considerations

A production rate-limiting design should define:

- What identifies a client: user, API key, IP address, or another identifier.
- The allowed request count.
- The time window.
- The Redis key structure and expiration policy.
- Behavior when Redis is unavailable.
- Whether limits vary by route or user role.
- How clients are informed that a limit was exceeded.

A common response for a rate-limited request is HTTP `429 Too Many Requests`, but confirm the application's actual response behavior.

## 11.3 Operational Considerations

- Keep Redis connection configuration in environment variables.
- Avoid storing secrets in the repository.
- Set sensible connection timeouts.
- Decide whether the API should fail open or fail closed if Redis is unavailable.
- Test rate-limit boundaries and expiry behavior.
- Monitor Redis availability and memory usage.

---

# 12. Docker and Runtime Packaging

Docker support is included in the project.

Containerization packages the application and its runtime dependencies so that development, testing, and deployment environments can be made more consistent.

## 12.1 Conceptual Runtime

```mermaid
flowchart TD
    Client[API Client]
    API[FastAPI Container]
    DB[(PostgreSQL Service)]
    Cache[(Redis Service)]

    Client --> API
    API --> DB
    API -. If configured .-> Cache
```

## 12.2 Docker Verification Checklist

Before documenting exact Docker commands, verify the current repository's Dockerfile and Compose configuration.

- Confirm the Python base image and version.
- Confirm how dependencies are installed.
- Confirm the application startup command.
- Confirm exposed ports.
- Confirm environment-variable handling.
- Confirm database and Redis service names.
- Confirm health checks and startup dependencies.
- Confirm persistent volumes for stateful services.
- Confirm that secrets are not baked into the image.
- Confirm whether migrations run manually, as a one-off task, or during startup.

Do not assume that a local `.env` file is automatically available inside a container. Verify the Compose configuration or deployment environment.

---

# 13. Automated Testing

pytest is used for automated testing. The project has previously reported a passing suite of nine tests. The exact test inventory and current coverage must be rechecked on the branch being released.

## 13.1 Testing Objectives

Tests should verify:

- Successful product creation.
- Product retrieval.
- Product listing.
- Filtering and pagination.
- Full and partial updates.
- Product deletion.
- Invalid input handling.
- Missing-resource handling.
- Database constraints.
- Authentication and authorization behavior.
- Rate-limiting behavior, where implemented.
- Migration upgrade and downgrade behavior.

## 13.2 Running Tests

From the project root with the virtual environment activated:

```powershell
pytest
```

Run with more detailed output:

```powershell
pytest -v
```

Run with short tracebacks:

```powershell
pytest -q
```

If coverage tooling is installed and configured:

```powershell
pytest --cov=app --cov-report=term-missing
```

The coverage command requires the relevant pytest coverage plugin. Confirm it is installed in the project's development dependencies.

## 13.3 Test Isolation

- Use a dedicated test database.
- Keep test data independent of development data.
- Clean up data between tests or use transaction rollback fixtures.
- Avoid relying on test execution order.
- Do not use production credentials in tests.
- Include both success and failure cases.
- Test security controls as well as business logic.

---

# 14. Local Development Setup

The commands below are a general setup sequence. Adjust dependency installation commands to match the current dependency-management files in the repository.

## 14.1 Prerequisites

- Supported Python version matching the project configuration.
- PostgreSQL installed and running.
- Git installed.
- A terminal such as PowerShell.
- Redis, if running Redis-dependent features locally.
- Docker Desktop, if using the container workflow.

## 14.2 Clone the Repository

```powershell
git clone <repository-url>
cd fastapi_product_management
```

Replace `<repository-url>` with the actual Git remote URL.

## 14.3 Create and Activate a Virtual Environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation due to execution policy, follow your organization's approved PowerShell policy rather than applying a broad security-policy change.

## 14.4 Install Dependencies

Use the dependency manager and files committed by the project. For a pip-based setup, the command may be:

```powershell
python -m pip install -r requirements.txt
```

If the repository uses `pyproject.toml` as its dependency source, follow the project's documented installation workflow instead.

## 14.5 Configure Environment Variables

1. Copy `.env.example` to `.env`.
2. Set local database credentials.
3. Set the intended `APP_ENV`.
4. Configure Redis values if required by the current implementation.
5. Keep `.env` out of Git.

## 14.6 Create Local Databases

Create the development, test, and migration-test databases if the application configuration expects all three. Use PostgreSQL tools or a database administration client.

Do not copy a real password into documentation or source control.

## 14.7 Apply Migrations

Confirm that the selected environment points to the intended local database, then run:

```powershell
alembic upgrade head
```

## 14.8 Start the API

A development command used during the project is:

```powershell
python -m uvicorn app.main:app --reload
```

The host, port, and reload settings should be adjusted for the current application configuration.

---

# 15. Continuous Integration

A GitHub Actions workflow has been added to the repository.

CI provides automated validation when code is pushed or a pull request is opened. The exact workflow triggers and jobs should be checked in `.github/workflows/`.

## 15.1 Recommended CI Stages

```mermaid
flowchart TD
    Push[Push / Pull Request]
    Checkout[Checkout Repository]
    Python[Set Up Python]
    Install[Install Dependencies]
    Lint[Static Checks, if configured]
    Tests[Run pytest]
    Result{Checks Passed?}
    Pass[Allow Review / Merge]
    Fail[Report Failure]

    Push --> Checkout
    Checkout --> Python
    Python --> Install
    Install --> Lint
    Lint --> Tests
    Tests --> Result
    Result -->|Yes| Pass
    Result -->|No| Fail
```

This diagram shows a recommended CI sequence. It is not a claim that every listed stage currently exists in the workflow.

## 15.2 CI Best Practices

- Pin or constrain dependencies appropriately.
- Use a supported Python version.
- Supply test-only environment variables through CI secrets or safe test configuration.
- Use service containers for PostgreSQL and Redis when tests require them.
- Never print secrets in workflow logs.
- Run migrations against a disposable CI database if migration checks are part of the pipeline.
- Make failed checks visible to reviewers.
- Keep CI commands aligned with the documented local test commands.

---

# 16. Git and Team Collaboration Workflow

The project has been developed using feature branches and pull requests.

## 16.1 Recommended Branch Model

- `main`: stable integration branch.
- `feature/<name>`: isolated feature development.
- `fix/<name>`: bug fixes.
- `docs/<name>`: documentation-only changes.

Use the actual branch-protection rules and naming convention configured by the team.

## 16.2 Feature Workflow

```mermaid
flowchart TD
    Main[Update Local Main]
    Branch[Create Feature Branch]
    Code[Implement Feature]
    Test[Run Tests and Checks]
    Commit[Commit Changes]
    Push[Push Feature Branch]
    PR[Open Pull Request]
    Review[Review and CI]
    Merge[Merge to Main]

    Main --> Branch
    Branch --> Code
    Code --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
    PR --> Review
    Review --> Merge
```

## 16.3 Useful Git Commands

Check the current branch and working tree:

```powershell
git status
git branch --show-current
```

Inspect local and remote branch tracking:

```powershell
git branch -vv
```

Review changes:

```powershell
git diff
git diff --staged
git diff --check
```

Stage and commit a focused change:

```powershell
git add <files>
git commit -m "type: describe the change"
```

Push the current branch:

```powershell
git push
```

Update local references:

```powershell
git fetch origin
```

Before opening a pull request:

1. Run the relevant tests.
2. Run `git diff --check`.
3. Confirm no secrets or local-only files are staged.
4. Review the final diff.
5. Push the branch.
6. Open a pull request with a clear summary and test evidence.

After merging, update the local main branch and remove stale feature branches according to team policy.

---

# 17. Security Practices

Security is a cross-cutting requirement, not a feature limited to the login endpoint.

## 17.1 Secrets Management

- Keep `.env` local and ignored by Git.
- Commit `.env.example` with placeholders only.
- Use a secrets manager or protected deployment variables for production.
- Rotate credentials that may have been exposed.
- Do not hardcode signing keys, database passwords, or Redis credentials.

## 17.2 API Security

- Validate all untrusted input.
- Authenticate protected operations.
- Authorize actions using server-side checks.
- Use HTTPS outside local development.
- Avoid returning internal exception details.
- Apply rate limits where appropriate.
- Keep dependencies updated.
- Review CORS configuration before deployment.
- Avoid logging passwords, tokens, and sensitive headers.

## 17.3 Database Security

- Use a least-privilege database account for the application.
- Separate development and test databases.
- Restrict network access to the database.
- Use secure credential storage.
- Back up production data and test restore procedures.
- Review migration scripts before execution.

---

# 18. Logging, Monitoring, and Reliability

A production deployment should provide enough operational visibility to diagnose problems without exposing sensitive information.

Recommended practices:

- Use structured application logs.
- Include request correlation identifiers where appropriate.
- Record application errors and important operational events.
- Monitor API latency and error rates.
- Monitor PostgreSQL connection and query health.
- Monitor Redis availability and resource usage when Redis is enabled.
- Add health and readiness checks where appropriate.
- Define backup and recovery procedures.
- Establish a deployment rollback procedure.

These are operational recommendations; the current monitoring implementation has not been verified in this document.

---

# 19. Troubleshooting Guide

## 19.1 PostgreSQL Password Authentication Failed

Possible causes:

- The `.env` password does not match the PostgreSQL user's password.
- The application is loading a different environment file.
- An environment variable overrides the expected value.
- The configured database user is incorrect.

Checks:

1. Confirm the intended `APP_ENV`.
2. Confirm the selected database name.
3. Confirm the username and host.
4. Test the same credentials with a PostgreSQL client.
5. Do not paste passwords into chat or commit them to Git.

## 19.2 `psql` Is Not Recognized in PowerShell

This usually means PostgreSQL's `bin` directory is not available on the current PATH.

Options:

- Use the full path to `psql.exe`.
- Add the PostgreSQL `bin` directory to PATH using the appropriate Windows environment-variable settings.
- Open a new terminal after changing PATH.

## 19.3 Alembic Connects to the Wrong Database

Before running a migration:

1. Inspect `APP_ENV`.
2. Inspect the database-selection logic in `app/database/connection.py`.
3. Verify the resolved database name without printing the password.
4. Run `alembic current` against the intended database.
5. Only then run the migration.

## 19.4 Alembic Reports No Such Table or Revision Problems

Check:

- Whether the expected migration file exists.
- Whether `migrations/env.py` imports the ORM models.
- Whether `Base.metadata` includes the Product model.
- Whether the target database has an `alembic_version` table.
- Whether the database is at the expected revision.

Do not use `stamp` as a shortcut unless the existing schema has been inspected and is known to match the migration history.

## 19.5 Tests Fail Because of Database State

- Confirm tests are using the test database.
- Confirm test fixtures create and clean up the expected data.
- Confirm no tests depend on execution order.
- Confirm migrations have been applied if the test setup expects a migrated schema.
- Never point destructive tests at production.

## 19.6 Redis-Related Failures

- Confirm Redis is running.
- Confirm the configured host and port.
- Confirm the application is loading the intended environment values.
- Check connection timeouts and logs.
- Verify the configured fallback behavior when Redis is unavailable.

---

# 20. Known Verification Items Before Release

The following should be checked against the current repository before this document is published as the authoritative technical specification.

- [ ] Confirm the complete repository tree and module names.
- [ ] Confirm exact product route paths and router prefixes.
- [ ] Confirm request and response schema fields.
- [ ] Confirm exact query parameter names and defaults.
- [ ] Confirm response status codes and error formats.
- [ ] Confirm authentication route paths, JWT claims, expiry, and signing configuration.
- [ ] Confirm role names and the permission matrix.
- [ ] Confirm Redis environment variables, key strategy, limits, and failure behavior.
- [ ] Confirm Dockerfile and Compose services and commands.
- [ ] Confirm GitHub Actions triggers, Python version, and actual jobs.
- [ ] Confirm current test count and coverage result.
- [ ] Confirm supported Python version and dependency installation command.
- [ ] Confirm production deployment, monitoring, backup, and recovery details if applicable.
- [ ] Confirm `.env` is not tracked and no credentials are present in Git history.

---

# 21. Future Enhancements

Potential future improvements, subject to project requirements:

1. Add a dedicated service layer if business logic is growing inside route handlers.
2. Add database indexes based on measured query patterns.
3. Add sorting and richer search capabilities.
4. Add consistent response pagination metadata.
5. Add API versioning when compatibility requirements justify it.
6. Add integration tests for authentication, authorization, Redis, and migrations.
7. Add structured logging and request correlation IDs.
8. Add health and readiness endpoints.
9. Add automated migration validation in CI.
10. Add production deployment documentation and rollback procedures.
11. Add database backup and restore runbooks.
12. Add load testing for high-volume endpoints.
13. Add API contract tests for client compatibility.

---

# 22. Glossary

| Term | Meaning |
|---|---|
| API | Application Programming Interface |
| REST | Architectural style for resource-oriented HTTP APIs |
| CRUD | Create, Read, Update, Delete |
| ORM | Object-Relational Mapper |
| Schema | Definition of accepted or returned data |
| Migration | Version-controlled database schema change |
| Alembic revision | A versioned migration script |
| JWT | JSON Web Token |
| Authentication | Verifying who a user is |
| Authorization | Determining what an authenticated user may do |
| RBAC | Role-Based Access Control |
| Redis | In-memory data store often used for caching and coordination |
| Rate limiting | Restricting request frequency |
| CI | Continuous Integration |
| Docker image | Packaged application runtime |
| Container | Isolated process environment created from an image |
| Test isolation | Preventing tests from interfering with each other or real data |

---

# 23. Conclusion

The Product Management API demonstrates a structured backend development approach using FastAPI, Pydantic, SQLAlchemy, and PostgreSQL. Its CRUD functionality, filtering, pagination, database constraints, and Alembic migration workflow provide the foundation for reliable product-data management.

The additional JWT authentication, RBAC, Redis-related functionality, Docker support, automated tests, and GitHub Actions CI extend the project toward a more production-oriented engineering workflow.

The most important maintenance principle is to keep application code, database migrations, automated tests, environment configuration, CI workflows, and documentation synchronized. Any schema, route, security, or infrastructure change should be reflected in the corresponding tests and documentation.

---

## Appendix A — Quick Command Reference

```powershell
# Activate virtual environment
.\.venv\Scripts\Activate.ps1

# Start development API
python -m uvicorn app.main:app --reload

# Run tests
pytest -v

# Check Git status
git status

# Check current branch
git branch --show-current

# Check whitespace errors
git diff --check

# Check current Alembic revision
alembic current

# Show Alembic history
alembic history

# Apply migrations
alembic upgrade head

# Generate a migration (review before applying)
alembic revision --autogenerate -m "describe schema change"
```

## Appendix B — Documentation Maintenance

Update this document whenever any of the following changes:

- API endpoints or request/response schemas.
- Database models, constraints, or migration revisions.
- Environment variables or database selection.
- Authentication, JWT, roles, or permissions.
- Redis configuration or rate-limiting behavior.
- Docker images, services, or startup commands.
- CI workflows and required checks.
- Test strategy or supported runtime versions.

**Documentation owner:** Project maintainers  
**Review frequency:** Whenever a material feature or infrastructure change is merged
