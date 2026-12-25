# Product Management API

A modular REST API built with **FastAPI, Pydantic, SQLAlchemy 2.x, PostgreSQL, and Redis**.

The application provides product management operations, request validation, database persistence, filtering, keyword search, pagination, JWT-based authentication, role-based authorization, Redis-backed login rate limiting, and Docker-based development infrastructure.

---

## Features

### Product Management
- Create, retrieve, update, partially update, and delete products.
- Validate request and response data using Pydantic.
- Persist product records in PostgreSQL using SQLAlchemy ORM.
- Filter products by minimum and maximum price.
- Search product names using case-insensitive keyword matching.
- Paginate product listings using `skip` and `limit`.
- Handle missing records and database integrity errors.

### Authentication and Authorization
- User registration and login.
- Secure password hashing using Argon2 through `pwdlib`.
- JWT-based authentication using PyJWT.
- Short-lived access tokens.
- Refresh tokens with refresh-token rotation.
- Logout endpoint.
- Role-based access control (RBAC).
- Protected product endpoints.
- Admin authorization for product write operations.

### Redis Integration
- Redis-backed login rate limiting.
- Separate Redis service in the Docker Compose environment.
- Configurable Redis connection through environment variables.

### Infrastructure and Development
- Dockerized FastAPI application.
- Docker Compose configuration for API, PostgreSQL, and Redis.
- PostgreSQL health checks.
- Redis health checks.
- API health checks.
- Persistent PostgreSQL storage using Docker volumes.
- Environment-based application configuration.
- Automated tests using pytest.

---

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python 3.13 |
| API framework | FastAPI |
| ASGI server | Uvicorn |
| Data validation | Pydantic |
| ORM | SQLAlchemy 2.x |
| Database | PostgreSQL |
| PostgreSQL driver | Psycopg 3 |
| Cache / rate limiting | Redis |
| Authentication | JWT / PyJWT |
| Password hashing | pwdlib / Argon2 |
| Environment configuration | python-dotenv |
| Testing | pytest, pytest-cov, HTTPX, fakeredis |
| Containerization | Docker |
| Container orchestration for local development | Docker Compose |

---

## Project Structure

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
│   ├── schemas/
│   │   ├── product.py
│   │   └── user.py
│   │
│   └── config.py
│
├── tests/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .env
├── .env.example
├── .gitignore
├── create_tables.py
├── requirements.txt
└── README.md
```

*The structure above represents the main application modules. Retain any additional modules or files present in the repository.*

### Main Module Responsibilities

| Module | Responsibility |
|---|---|
| `app/main.py` | Creates the FastAPI application and registers routers. |
| `app/routers/product.py` | Defines product CRUD endpoints. |
| `app/routers/auth.py` | Defines registration, login, refresh, and logout endpoints. |
| `app/schemas/` | Defines Pydantic request and response schemas. |
| `app/models/` | Defines SQLAlchemy ORM models. |
| `app/database/base.py` | Defines the declarative ORM base. |
| `app/database/connection.py` | Configures the SQLAlchemy engine and session factory. |
| `app/dependencies/database.py` | Provides database-session dependency logic. |
| `app/dependencies/auth.py` | Handles authentication and authorization dependencies. |
| `app/config.py` | Loads application security and infrastructure configuration. |
| `tests/` | Contains automated application tests. |
| `Dockerfile` | Defines the API container image. |
| `docker-compose.yml` | Configures API, PostgreSQL, and Redis services. |
| `create_tables.py` | Creates database tables using registered SQLAlchemy metadata. |

---

## Application Architecture

### Request Flow

```text
                    Client
                      |
                      v
                FastAPI Application
                      |
            +---------+----------+
            |                    |
            v                    v
       Auth Router          Product Router
            |                    |
            v                    v
     Authentication       JWT Authentication
            |                    |
            v                    v
       Redis Rate           RBAC Authorization
        Limiting                  |
            |                    |
            v                    v
       PostgreSQL          Product Operations
            |                    |
            +---------+----------+
                      |
                      v
                SQLAlchemy ORM
                      |
                      v
                  PostgreSQL
```

### Docker Compose Architecture

```text
                 Docker Compose Network
                          |
             +------------+------------+
             |            |            |
             v            v            v
          FastAPI      PostgreSQL     Redis
          Container    Container      Container
             |            |            |
             |            |            |
          Port 8000    Port 5433    Port 6380
             |
             v
          Client
```

Within the Docker Compose network, the API connects to PostgreSQL using `db:5432` and Redis using `redis:6379`. The host ports are used for access from the local machine.

---

## Prerequisites

For local development:

- Python 3.13
- PostgreSQL
- Git

For Docker-based development:

- Docker Desktop
- Docker Compose

Verify your installed versions:

```powershell
python --version
docker --version
docker compose version
```

---

## Environment Configuration

Create a local `.env` file in the project root.

Do not commit `.env` to Git.

Example configuration:

```dotenv
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=product_management_db
DB_USER=your_database_user
DB_PASSWORD=your_database_password

# JWT Authentication
JWT_SECRET_KEY=your_secure_random_secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Redis
REDIS_URL=redis://localhost:6379/0
```

For Docker Compose, the application uses the internal service names and ports:

```text
DB_HOST=db
DB_PORT=5432
REDIS_URL=redis://redis:6379/0
```

The Compose configuration should override the corresponding local connection settings for the API container.

Generate a strong, random JWT secret for local development. Never use example secrets or commit real credentials.

The committed `.env.example` should contain placeholders only.

---

## Option 1: Run Locally

### 1. Clone the repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd fastapi_product_management
```

### 2. Create a virtual environment

```powershell
python -m venv .auth
.\.auth\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

```sql
CREATE DATABASE product_management_db;
```

Configure the database credentials in `.env`.

### 5. Start PostgreSQL and Redis

Ensure PostgreSQL and Redis are running and accessible using the connection details in `.env`.

### 6. Create database tables

```powershell
python create_tables.py
```

### 7. Start the FastAPI application

```powershell
python -m uvicorn app.main:app --reload
```

---

## Option 2: Run Using Docker Compose

Docker Compose starts the API, PostgreSQL, and Redis services together.

### 1. Build and start containers

```powershell
docker compose up --build -d
```

### 2. Check running containers

```powershell
docker compose ps
```

### 3. View application logs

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

### 4. Verify PostgreSQL

```powershell
docker compose exec db pg_isready
```

### 5. Verify Redis

```powershell
docker compose exec redis redis-cli ping
```

Expected response:

```text
PONG
```

### 6. Verify the API

Open:

```text
http://localhost:8000/
```

Swagger documentation:

```text
http://localhost:8000/docs
```

### 7. Stop containers

```powershell
docker compose down
```

To remove containers and the associated named volumes:

```powershell
docker compose down -v
```

**Warning:** The `-v` option removes persistent Docker volumes, including the PostgreSQL data stored in them. Use it only when you intentionally want to delete that data.

---

## API Documentation

After starting the application, access:

| Resource | URL |
|---|---|
| Root endpoint | http://localhost:8000/ |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI schema | http://localhost:8000/openapi.json |

---

## API Endpoints

### Authentication Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `POST` | `/auth/register` | Register a new user. |
| `POST` | `/auth/login` | Authenticate a user and issue tokens. |
| `POST` | `/auth/refresh` | Refresh authentication tokens. |
| `POST` | `/auth/logout` | Log out through the application's refresh-token handling. |

### Product Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Returns the API welcome/status response. |
| `POST` | `/products/` | Creates a product. |
| `GET` | `/products/` | Lists products with filters and pagination. |
| `GET` | `/products/{product_id}` | Retrieves a product by ID. |
| `PUT` | `/products/{product_id}` | Replaces editable product fields. |
| `PATCH` | `/products/{product_id}` | Partially updates a product. |
| `DELETE` | `/products/{product_id}` | Deletes a product by ID. |
| `GET` | `/products/resource-test` | Demonstrates a yield-based resource dependency. |

Refer to Swagger UI for the exact request schemas, response schemas, and status codes.

---

## Authentication Workflow

The application uses JWT-based authentication.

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

### Access Token

- Used to authenticate requests to protected endpoints.
- Configured with a short expiration period.
- Sent using the HTTP Bearer authentication scheme.

Example header:

```http
Authorization: Bearer <access_token>
```

### Refresh Token

- Used to obtain a new access token.
- Supports refresh-token rotation.
- Has a separate expiration period from the access token.

### Password Security

Passwords are hashed using Argon2 through `pwdlib`. Plain-text passwords should never be stored in the database.

### Logout

The logout endpoint handles refresh-token invalidation according to the application's implementation. Access tokens are stateless and remain valid until their configured expiration.

---

## Role-Based Access Control (RBAC)

The API uses role-based authorization to restrict access to protected operations.

| Operation | Authorization |
|---|---|
| Authentication endpoints | Based on the endpoint's authentication requirements. |
| Protected product operations | Authenticated user required. |
| Product write operations | Admin role required. |

Authentication verifies who the user is. Authorization determines which operations that user is allowed to perform.

---

## Redis-Based Login Rate Limiting

Redis is integrated into the authentication workflow to support login rate limiting.

```text
       Login Request
             |
             v
       Redis Check
             |
       +-----+------+
       |            |
       v            v
   Limit OK     Limit Exceeded
       |            |
       v            v
 Validate User   Reject Request
       |
       v
 Authenticate
```

Redis is configured through `REDIS_URL`.

For Docker Compose, the API uses:

```text
redis://redis:6379/0
```

---

## Product Filtering and Pagination

The product listing endpoint supports the following query parameters:

| Parameter | Purpose |
|---|---|
| `min_price` | Filters products at or above the minimum price. |
| `max_price` | Filters products at or below the maximum price. |
| `keyword` | Searches product names using case-insensitive matching. |
| `skip` | Number of records to skip. |
| `limit` | Maximum number of records returned. |

Example:

```http
GET /products/?min_price=100&max_price=2000&keyword=mouse&skip=0&limit=10
```

---

## Validation and Database Integrity

The API uses Pydantic schemas for request validation and response serialization.

SQLAlchemy models represent persisted database records and define database-level constraints.

Examples:

- `price > 0`
- `quantity >= 0`

Application-level validation provides useful client feedback, while database constraints protect persisted data.

---

## Testing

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

The test suite includes application behavior, authentication-related functionality, and supporting components. Run the tests against the intended test configuration rather than a production database.

---

## Docker and Dependency Validation

Check installed package compatibility inside the API container:

```powershell
docker compose exec api python -m pip check
```

Rebuild the application after changing dependencies:

```powershell
docker compose up --build -d
```

Check container status:

```powershell
docker compose ps
```

---

## Security Notes

- Never commit `.env` or real credentials.
- Use strong JWT signing secrets.
- Store password hashes, never plain-text passwords.
- Protect sensitive endpoints using authentication and authorization.
- Apply rate limiting to sensitive authentication operations.
- Use dedicated database credentials.
- Avoid exposing PostgreSQL or Redis publicly without a secured deployment design.
- Use HTTPS in deployed environments.
- Review token expiration and refresh-token handling before production deployment.

---

## Current Project Status

| Area | Implementation status |
|---|---|
| FastAPI application | Implemented |
| Product CRUD APIs | Implemented |
| Pydantic validation | Implemented |
| PostgreSQL integration | Implemented |
| SQLAlchemy ORM | Implemented |
| Filtering and pagination | Implemented |
| JWT authentication | Implemented |
| Password hashing | Implemented |
| Refresh-token workflow | Implemented |
| Role-based authorization | Implemented |
| Redis login rate limiting | Implemented |
| Automated tests | Implemented |
| Dockerfile | Implemented |
| Docker Compose | Implemented |
| PostgreSQL and Redis containers | Validated locally |
| API container | Validated locally |
| GitHub Actions CI/CD | Planned |

---

## Development Workflow

Before committing changes:

```powershell
git status
python -m pytest tests/ -v
```

For Docker-based validation:

```powershell
docker compose up --build -d
docker compose ps
docker compose logs api
```

Review the changes and commit them on the feature branch:

```powershell
git add README.md
git commit -m "docs: update README with authentication and Docker setup"
git push
```

---

## Upcoming Improvements

The next planned development activities include:

1. GitHub Actions CI workflow for automated testing.
2. Pull-request validation before merging into `main`.
3. Further integration and deployment automation as the project evolves.

---

## License

Add a license file and update this section before publishing the repository publicly.