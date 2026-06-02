# 03 — Routing, Parameters, Status Codes, and Error Handling

## Routes in FastAPI

A **route** is the combination of an HTTP method + a URL path.

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")           # GET request to "/"
@app.post("/items")     # POST request to "/items"
@app.put("/items/1")    # PUT request to "/items/1"
@app.delete("/items/1") # DELETE request to "/items/1"
```

---

## Static vs Dynamic Routes

### Static Route

URL is fixed — same every time.

```python
@app.get("/about")
def about():
    return {"page": "about"}
```

### Dynamic Route (Path Parameters)

URL contains a **variable segment**.

```python
@app.get("/cars/{car_id}")
def get_car(car_id: int):
    return {"car_id": car_id}
```

- `{car_id}` is a **path parameter**
- FastAPI automatically validates and converts the type (`int`, `str`, `float`, etc.)
- If `car_id` is not an integer, FastAPI returns a `422` automatically

```mermaid
flowchart LR
    A[GET /cars/42] --> B{FastAPI Router}
    B --> C[Match: /cars/{car_id}]
    C --> D[Validate: car_id = 42 as int]
    D --> E[Call get_car function]
    E --> F[Return JSON response]
```

---

## Query Parameters

Query parameters are appended to the URL after `?`.

```
GET /cars?brand=Toyota&min_price=10000
```

```python
@app.get("/cars")
def get_cars(brand: str = None, min_price: int = 0):
    return {"brand": brand, "min_price": min_price}
```

- Parameters with default values are **optional**
- Parameters without defaults are **required**

### Path vs Query Parameters

|          | Path Param                   | Query Param                            |
| -------- | ---------------------------- | -------------------------------------- |
| Location | Inside URL path `/cars/{id}` | After `?` in URL `/cars?brand=Toyota`  |
| Purpose  | Identify a specific resource | Filter, sort, or paginate a collection |
| Required | Yes (by default)             | Usually optional                       |
| Example  | `/users/5`                   | `/users?role=admin`                    |

---

## HTTP Status Codes in FastAPI

### Setting Status Codes on Routes

```python
from fastapi import FastAPI, status

@app.post("/cars", status_code=status.HTTP_201_CREATED)
def create_car():
    return {"message": "Car created"}

@app.delete("/cars/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_car(car_id: int):
    pass  # 204 returns no body
```

### Why use `status.HTTP_201_CREATED` instead of just `201`?

- More readable and self-documenting
- Avoids hard-coded magic numbers
- IDE autocompletion shows all valid codes

---

## Exception Handling

### Raising HTTP Errors

```python
from fastapi import FastAPI, HTTPException, status

cars_db = [{"id": 1, "brand": "Toyota"}, {"id": 2, "brand": "Honda"}]

@app.get("/cars/{car_id}")
def get_car(car_id: int):
    car = next((c for c in cars_db if c["id"] == car_id), None)
    if car is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Car with id {car_id} not found"
        )
    return car
```

### Error Flow

```mermaid
flowchart TD
    A[Request: GET /cars/99] --> B[Look up car_id=99 in DB]
    B --> C{Found?}
    C -- Yes --> D[Return car data - 200 OK]
    C -- No --> E[raise HTTPException 404]
    E --> F[FastAPI catches it]
    F --> G[Return JSON error response]
    G --> H["{'detail': 'Car with id 99 not found'}"]
```

### Custom Exception Response Shape

```json
{
  "detail": "Car with id 99 not found"
}
```

---

## Pagination

For large datasets, return a slice of results instead of everything.

```python
@app.get("/cars")
def get_cars(page: int = 1, limit: int = 10):
    start = (page - 1) * limit
    end = start + limit
    return {
        "page": page,
        "limit": limit,
        "data": cars_db[start:end],
        "total": len(cars_db)
    }
```

### Pagination Flow

```mermaid
flowchart LR
    A["GET /cars?page=2&limit=5"] --> B[FastAPI]
    B --> C["start = (2-1)*5 = 5"]
    C --> D["end = 5 + 5 = 10"]
    D --> E["Return items[5:10]"]
```

### Example Requests

| URL                     | Returns                |
| ----------------------- | ---------------------- |
| `/cars`                 | Page 1, first 10 items |
| `/cars?page=2&limit=5`  | Items 6–10             |
| `/cars?page=3&limit=20` | Items 41–60            |

---

## Putting It All Together — Router Example

```python
from fastapi import APIRouter, HTTPException, status

router = APIRouter()

cars_db = []

@router.get("/", status_code=status.HTTP_200_OK)
def list_cars(page: int = 1, limit: int = 10):
    start = (page - 1) * limit
    return cars_db[start:start + limit]

@router.get("/{car_id}", status_code=status.HTTP_200_OK)
def get_car(car_id: int):
    car = next((c for c in cars_db if c["id"] == car_id), None)
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return car

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_car(car: dict):
    cars_db.append(car)
    return car

@router.delete("/{car_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_car(car_id: int):
    global cars_db
    cars_db = [c for c in cars_db if c["id"] != car_id]
```
