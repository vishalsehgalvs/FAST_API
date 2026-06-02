# 05 — CRUD Operations, Response Models, and Dependency Injection

## What is CRUD?

CRUD = **C**reate, **R**ead, **U**pdate, **D**elete — the four fundamental database operations.

| Operation      | HTTP Method | URL Pattern  | Description            |
| -------------- | ----------- | ------------ | ---------------------- |
| Create         | `POST`      | `/cars`      | Add a new car          |
| Read (list)    | `GET`       | `/cars`      | Get all cars           |
| Read (single)  | `GET`       | `/cars/{id}` | Get one car by ID      |
| Update         | `PUT`       | `/cars/{id}` | Replace the whole car  |
| Partial Update | `PATCH`     | `/cars/{id}` | Update specific fields |
| Delete         | `DELETE`    | `/cars/{id}` | Remove a car           |

```mermaid
flowchart TD
    Client -->|POST /cars| C[Create]
    Client -->|GET /cars| R1[Read All]
    Client -->|GET /cars/1| R2[Read One]
    Client -->|PUT /cars/1| U[Update]
    Client -->|DELETE /cars/1| D[Delete]
    C & R1 & R2 & U & D --> DB[(JSON Database)]
```

---

## Local JSON Database

For development, store data in a JSON file instead of a real database.

### `database/fake_db.json`

```json
[
  { "id": 1, "brand": "Toyota", "model": "Camry", "price": 25000 },
  { "id": 2, "brand": "Honda", "model": "Civic", "price": 22000 }
]
```

### `database/db.py` — Helper to read/write

```python
import json
import os

DB_PATH = "database/fake_db.json"

def read_db() -> list:
    if not os.path.exists(DB_PATH):
        return []
    with open(DB_PATH, "r") as f:
        return json.load(f)

def write_db(data: list) -> None:
    with open(DB_PATH, "w") as f:
        json.dump(data, f, indent=4)
```

---

## Pydantic Models for CRUD

Define separate models for request (input) vs response (output):

```python
from pydantic import BaseModel, Field
from typing import Optional

# Input: client sends this when creating
class CarCreate(BaseModel):
    brand: str = Field(min_length=2)
    model: str
    year: int = Field(ge=1900, le=2030)
    price: float = Field(gt=0)

# Internal: stored in the database (includes ID)
class Car(CarCreate):
    id: int

# Input for update: all fields optional (for PATCH)
class CarUpdate(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    year: Optional[int] = None
    price: Optional[float] = None
```

---

## Full CRUD Implementation

```python
from fastapi import APIRouter, HTTPException, status
from models.car import Car, CarCreate, CarUpdate
from database.db import read_db, write_db

router = APIRouter()

# ---------- READ ALL ----------
@router.get("/", response_model=list[Car])
def list_cars(page: int = 1, limit: int = 10):
    db = read_db()
    start = (page - 1) * limit
    return db[start:start + limit]

# ---------- READ ONE ----------
@router.get("/{car_id}", response_model=Car)
def get_car(car_id: int):
    db = read_db()
    car = next((c for c in db if c["id"] == car_id), None)
    if car is None:
        raise HTTPException(status_code=404, detail="Car not found")
    return car

# ---------- CREATE ----------
@router.post("/", response_model=Car, status_code=status.HTTP_201_CREATED)
def create_car(car: CarCreate):
    db = read_db()
    new_id = max((c["id"] for c in db), default=0) + 1
    new_car = {"id": new_id, **car.model_dump()}
    db.append(new_car)
    write_db(db)
    return new_car

# ---------- UPDATE (full) ----------
@router.put("/{car_id}", response_model=Car)
def update_car(car_id: int, car: CarCreate):
    db = read_db()
    index = next((i for i, c in enumerate(db) if c["id"] == car_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Car not found")
    db[index] = {"id": car_id, **car.model_dump()}
    write_db(db)
    return db[index]

# ---------- PARTIAL UPDATE ----------
@router.patch("/{car_id}", response_model=Car)
def patch_car(car_id: int, car: CarUpdate):
    db = read_db()
    index = next((i for i, c in enumerate(db) if c["id"] == car_id), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Car not found")
    # Only update fields that were actually sent
    update_data = car.model_dump(exclude_unset=True)
    db[index].update(update_data)
    write_db(db)
    return db[index]

# ---------- DELETE ----------
@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_car(car_id: int):
    db = read_db()
    original_length = len(db)
    db = [c for c in db if c["id"] != car_id]
    if len(db) == original_length:
        raise HTTPException(status_code=404, detail="Car not found")
    write_db(db)
```

---

## Response Models

`response_model` tells FastAPI what shape the response should take.

```python
@router.get("/{car_id}", response_model=Car)
def get_car(car_id: int):
    ...
```

### Why use `response_model`?

- **Filters fields**: strips any extra fields (e.g., passwords) from the response
- **Documents the API**: Swagger shows the exact shape of the response
- **Validates output**: FastAPI validates the outgoing data against the model

```mermaid
flowchart LR
    DB[(Database record with extra fields)] --> Handler[Route handler]
    Handler -->|response_model=Car| Filter[FastAPI strips non-Car fields]
    Filter --> Client[Client receives clean JSON]
```

### Separate Input vs Output Models

```python
class UserCreate(BaseModel):
    username: str
    password: str          # accepted in input

class UserResponse(BaseModel):
    id: int
    username: str          # password is NOT here — never returned to client
```

```python
@router.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    hashed = hash_password(user.password)
    # save to db...
    return {"id": 1, "username": user.username}
    # password is automatically stripped by response_model
```

---

## Dependency Injection

Dependency injection lets you share common logic across multiple routes without repeating yourself.

### Without Dependency Injection (repetitive)

```python
@router.get("/cars")
def list_cars(page: int = 1, limit: int = 10):
    ...

@router.get("/users")
def list_users(page: int = 1, limit: int = 10):
    ...

@router.get("/orders")
def list_orders(page: int = 1, limit: int = 10):
    ...
```

### With Dependency Injection (DRY)

```python
from fastapi import Depends

def get_pagination(page: int = 1, limit: int = 10) -> dict:
    return {"skip": (page - 1) * limit, "limit": limit}

@router.get("/cars")
def list_cars(pagination: dict = Depends(get_pagination)):
    db = read_db()
    return db[pagination["skip"]:pagination["skip"] + pagination["limit"]]

@router.get("/users")
def list_users(pagination: dict = Depends(get_pagination)):
    ...
```

### Common Use Cases for Dependency Injection

```mermaid
graph TD
    DI[Depends] --> Auth[Authentication - verify token]
    DI --> Pagination[Pagination - page and limit params]
    DI --> DB[Database connection - get DB session]
    DI --> Settings[Config - load environment settings]
```

| Use Case       | What the dependency does              |
| -------------- | ------------------------------------- |
| Authentication | Verify JWT token, return current user |
| Pagination     | Parse page/limit, return skip/limit   |
| Database       | Open DB session, close after request  |
| Permissions    | Check if user has required role       |

### Authentication Dependency Example

```python
from fastapi import Depends, HTTPException, Header

def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != "my-secret-key":
        raise HTTPException(status_code=401, detail="Invalid API key")
    return x_api_key

@router.get("/protected")
def protected_route(api_key: str = Depends(verify_api_key)):
    return {"message": "You have access"}
```
