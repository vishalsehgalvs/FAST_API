# 01 — API Fundamentals and Architecture

## What is an API?

**API** = Application Programming Interface

An API is a contract between two pieces of software — it defines how they communicate with each other.

```mermaid
sequenceDiagram
    participant Client as Client (Browser / App)
    participant API as API Server
    participant DB as Database / Service

    Client->>API: HTTP Request (GET /cars)
    API->>DB: Query data
    DB-->>API: Return data
    API-->>Client: HTTP Response (JSON)
```

### Why APIs are Essential

- Allow **frontend and backend to be developed independently**
- Enable **third-party integrations** (e.g., payment gateways, maps, ML models)
- Make services **reusable** across multiple clients (web, mobile, IoT)
- Foundation of modern **microservices architecture**

---

## Monolithic vs Microservices Architecture

### Monolithic Architecture

Everything is bundled into one single application.

```mermaid
graph TD
    subgraph Monolithic App
        UI[UI Layer]
        BL[Business Logic]
        DA[Data Access Layer]
        DB[(Database)]
    end
    UI --> BL --> DA --> DB
```

| Pros                        | Cons                           |
| --------------------------- | ------------------------------ |
| Simple to develop initially | Hard to scale individual parts |
| Easy to test end-to-end     | One bug can break everything   |
| Single deployment           | Slow deployments as app grows  |
|                             | Technology lock-in             |

---

### Microservices Architecture

Application is broken into small, independent services that communicate via APIs.

```mermaid
graph TD
    Client -->|HTTP| GW[API Gateway]
    GW --> US[User Service]
    GW --> PS[Product Service]
    GW --> OS[Order Service]
    GW --> ML[ML Prediction Service]
    US --> DB1[(Users DB)]
    PS --> DB2[(Products DB)]
    OS --> DB3[(Orders DB)]
    ML --> Model[(ML Model)]
```

| Pros                              | Cons                             |
| --------------------------------- | -------------------------------- |
| Each service scales independently | More complex to manage           |
| Teams can work independently      | Network latency between services |
| Different tech stacks per service | Requires good DevOps practices   |
| Fault isolation                   | Harder to test end-to-end        |

---

## Why FastAPI?

### Comparison with Django and Flask

| Feature             | Django               | Flask           | **FastAPI**                                          |
| ------------------- | -------------------- | --------------- | ---------------------------------------------------- |
| Type                | Full-stack framework | Micro framework | API framework                                        |
| Speed               | Slow                 | Medium          | **Very fast** (one of the fastest Python frameworks) |
| Built-in validation | No                   | No              | **Yes (Pydantic)**                                   |
| Auto docs           | No                   | No              | **Yes (Swagger + ReDoc)**                            |
| Async support       | Partial              | Partial         | **Native async/await**                               |
| Learning curve      | Steep                | Low             | Low-Medium                                           |
| Best for            | Full web apps        | Simple APIs     | **Production APIs, ML APIs**                         |

### Why Choose FastAPI

- **Performance**: built on Starlette (async) — comparable to Node.js and Go
- **Auto-generated docs**: Swagger UI at `/docs` and ReDoc at `/redoc` out of the box
- **Type hints + Pydantic**: automatic request validation and serialization
- **Modern Python**: uses Python 3.7+ type hints natively
- **Developer friendly**: excellent editor support, less boilerplate

```mermaid
graph LR
    FastAPI --> Starlette[Starlette - ASGI Web Framework]
    FastAPI --> Pydantic[Pydantic - Data Validation]
    Starlette --> Uvicorn[Uvicorn - ASGI Server]
```

---

## Core Components

### Starlette

- The **ASGI web framework** underlying FastAPI
- Handles: routing, middleware, WebSockets, background tasks, request/response lifecycle
- ASGI = Asynchronous Server Gateway Interface (successor to WSGI)

### Pydantic

- **Data validation and serialization** library using Python type hints
- Automatically validates incoming request bodies
- Raises clear errors when data doesn't match the expected schema
- Used for both request models and response models
