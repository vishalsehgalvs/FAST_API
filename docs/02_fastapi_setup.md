# 02 — FastAPI Setup and Project Structure

## HTTP Protocol Basics

Before building APIs, understand how HTTP works.

### Request-Response Cycle

```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server

    C->>S: HTTP Request
    Note right of C: Method: GET / POST / PUT / DELETE<br/>URL: /api/endpoint<br/>Headers: Content-Type, Auth token<br/>Body: JSON data (for POST/PUT)

    S-->>C: HTTP Response
    Note left of S: Status Code: 200 / 201 / 404 / 422<br/>Headers: Content-Type<br/>Body: JSON data
```

### HTTP Methods Summary

| Method   | Purpose                 | Has Body? |
| -------- | ----------------------- | --------- |
| `GET`    | Read / fetch data       | No        |
| `POST`   | Create new resource     | Yes       |
| `PUT`    | Update entire resource  | Yes       |
| `PATCH`  | Update partial resource | Yes       |
| `DELETE` | Delete a resource       | No        |

### Common HTTP Status Codes

| Code                        | Meaning                                           |
| --------------------------- | ------------------------------------------------- |
| `200 OK`                    | Request succeeded                                 |
| `201 Created`               | Resource created                                  |
| `204 No Content`            | Success but no data to return                     |
| `400 Bad Request`           | Client sent invalid data                          |
| `401 Unauthorized`          | Authentication required                           |
| `403 Forbidden`             | Authenticated but not allowed                     |
| `404 Not Found`             | Resource doesn't exist                            |
| `422 Unprocessable Entity`  | Validation failed (FastAPI default for bad input) |
| `500 Internal Server Error` | Server-side error                                 |

---

## Installation

### Requirements

```bash
pip install fastapi        # The FastAPI framework
pip install uvicorn        # ASGI server to run the app
pip install pydantic       # Usually installed with FastAPI
```

### Or using a requirements.txt

```
fastapi
uvicorn[standard]
pydantic
```

```bash
pip install -r requirements.txt
```

### Running the App

```bash
uvicorn main:app --reload
```

- `main` = the Python file name (`main.py`)
- `app` = the FastAPI instance variable name
- `--reload` = auto-restart on code changes (development only)

---

## Your First FastAPI App

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, World!"}
```

### Auto-generated Documentation

Once running, visit:

- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`
- **OpenAPI JSON**: `http://127.0.0.1:8000/openapi.json`

---

## Project Structure (Production)

For a scalable FastAPI project, organize code like this:

```
my_project/
│
├── main.py                  # Entry point — creates the FastAPI app
│
├── routers/                 # Route handlers grouped by feature
│   ├── __init__.py
│   ├── users.py
│   ├── products.py
│   └── ml.py
│
├── models/                  # Pydantic schemas (request/response)
│   ├── __init__.py
│   ├── user.py
│   └── product.py
│
├── services/                # Business logic layer
│   ├── __init__.py
│   ├── user_service.py
│   └── ml_service.py
│
├── database/                # Data access layer
│   ├── __init__.py
│   └── fake_db.json
│
├── utils/                   # Utility functions / helpers
│   └── helpers.py
│
├── requirements.txt
└── .env                     # Environment variables (never commit)
```

### Why This Structure?

```mermaid
graph TD
    M[main.py] -->|includes| R1[routers/users.py]
    M -->|includes| R2[routers/products.py]
    R1 -->|uses| S1[services/user_service.py]
    R2 -->|uses| S2[services/product_service.py]
    S1 -->|reads/writes| DB[(database/fake_db.json)]
    S2 -->|reads/writes| DB
    R1 -->|validates with| MOD1[models/user.py]
    R2 -->|validates with| MOD2[models/product.py]
```

| Layer       | Responsibility                                           |
| ----------- | -------------------------------------------------------- |
| `main.py`   | App creation, middleware, router registration            |
| `routers/`  | HTTP route definitions (URL paths and methods)           |
| `models/`   | Pydantic classes — what data looks like going in and out |
| `services/` | Business logic — what the app actually does              |
| `database/` | Data storage interaction                                 |
| `utils/`    | Shared helper functions                                  |

---

## main.py Pattern

```python
from fastapi import FastAPI
from routers import users, products, ml

app = FastAPI(
    title="My API",
    description="FastAPI + ML backend",
    version="1.0.0"
)

# Register routers
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(products.router, prefix="/products", tags=["Products"])
app.include_router(ml.router, prefix="/ml", tags=["Machine Learning"])

@app.get("/")
def root():
    return {"status": "API is running"}
```

- `prefix` = base URL for all routes in that router (e.g., `/users/1` not just `/1`)
- `tags` = how routes are grouped in Swagger docs
