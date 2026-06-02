# FastAPI + Machine Learning — Complete Notes

> Based on the tutorial by **Dhanesh Malviya** (Co-Founder, Sheryians Coding School)

---

## What This Course Covers

A complete backend system built with FastAPI, integrated with a Machine Learning model, and deployed with a Streamlit frontend.

```mermaid
flowchart TD
    A[FastAPI Fundamentals] --> B[Project Structure]
    B --> C[Routing & Parameters]
    C --> D[Pydantic Validation]
    D --> E[CRUD Operations]
    E --> F[ML Model Integration]
    F --> G[Streamlit Frontend]
    G --> H[Deployment]
```

---

## Notes Structure

| File                                                                       | Topics                                                                                             |
| -------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| [01_api_and_architecture.md](01_api_and_architecture.md)                   | What is an API, Monolithic vs Microservices, Why FastAPI                                           |
| [02_fastapi_setup.md](02_fastapi_setup.md)                                 | Pydantic, Starlette, HTTP protocol, Installation, Project structure                                |
| [03_routing_and_parameters.md](03_routing_and_parameters.md)               | First route, HTTP methods, Path params, Query params, Status codes, Exception handling, Pagination |
| [04_pydantic_validation.md](04_pydantic_validation.md)                     | Pydantic basics, Field validation, Nested models, Custom validators, Computed fields               |
| [05_crud_and_advanced.md](05_crud_and_advanced.md)                         | CRUD operations, Response models, Dependency injection                                             |
| [06_ml_integration_and_deployment.md](06_ml_integration_and_deployment.md) | Car Price Prediction API, Streamlit frontend, Deploying on Render and Streamlit Cloud              |

---

## Tech Stack

```mermaid
graph LR
    FE[Streamlit Frontend] -->|HTTP requests| API[FastAPI Backend]
    API -->|loads| ML[ML Model - Car Price]
    API -->|reads/writes| DB[(JSON Database)]
    API -->|deployed on| R[Render]
    FE -->|deployed on| SC[Streamlit Cloud]
```

---

## Prerequisites

- Basic Python knowledge
- Understanding of functions and classes
- Familiarity with the terminal / command line
