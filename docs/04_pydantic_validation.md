# 04 — Pydantic: Data Validation and Serialization

## What is Pydantic?

Pydantic is a Python library for **data validation using type hints**. FastAPI uses it for:

- Validating **incoming request bodies**
- Serializing **outgoing response data**
- Providing **clear error messages** when data doesn't match the schema

```mermaid
flowchart LR
    A[Client sends JSON body] --> B[Pydantic Model]
    B --> C{Valid?}
    C -- Yes --> D[Python object passed to route handler]
    C -- No --> E[422 Unprocessable Entity with error details]
```

---

## Basic Pydantic Model

```python
from pydantic import BaseModel

class Car(BaseModel):
    brand: str
    model: str
    year: int
    price: float
    is_available: bool = True  # default value
```

### Using it in a route

```python
@app.post("/cars")
def create_car(car: Car):
    # car is now a validated Python object
    return {"received": car.model_dump()}
```

If a client sends:

```json
{
  "brand": "Toyota",
  "model": "Camry",
  "year": "not_a_number",
  "price": 25000
}
```

FastAPI automatically returns `422` with a detailed error explaining `year` must be an integer.

---

## Field with Constraints

Use `Field` from Pydantic to add validation rules beyond just the type.

```python
from pydantic import BaseModel, Field

class Car(BaseModel):
    brand: str = Field(min_length=2, max_length=50)
    model: str = Field(min_length=1)
    year: int = Field(ge=1900, le=2025)   # ge = greater than or equal, le = less than or equal
    price: float = Field(gt=0)             # gt = greater than
    mileage: int = Field(ge=0, default=0)
```

### Field Constraint Shortcuts

| Constraint    | Meaning               | Types          |
| ------------- | --------------------- | -------------- |
| `gt=`         | Greater than          | `int`, `float` |
| `ge=`         | Greater than or equal | `int`, `float` |
| `lt=`         | Less than             | `int`, `float` |
| `le=`         | Less than or equal    | `int`, `float` |
| `min_length=` | Minimum string length | `str`          |
| `max_length=` | Maximum string length | `str`          |
| `pattern=`    | Regex pattern         | `str`          |
| `default=`    | Default value         | Any            |

---

## Annotated (Alternative syntax)

`Annotated` lets you attach metadata to type hints without calling `Field()` directly in the class body.

```python
from typing import Annotated
from pydantic import BaseModel, Field

# Without Annotated
class Car(BaseModel):
    price: float = Field(gt=0, le=1_000_000)

# With Annotated (same result)
PositivePrice = Annotated[float, Field(gt=0, le=1_000_000)]

class Car(BaseModel):
    price: PositivePrice
```

`Annotated` is useful when you reuse the same constraint across multiple models.

---

## Nested Models

A Pydantic model can contain another Pydantic model as a field.

```python
from pydantic import BaseModel

class Engine(BaseModel):
    horsepower: int
    fuel_type: str
    displacement: float

class Car(BaseModel):
    brand: str
    model: str
    engine: Engine          # nested model
    price: float
```

### JSON input expected:

```json
{
  "brand": "BMW",
  "model": "M3",
  "engine": {
    "horsepower": 503,
    "fuel_type": "petrol",
    "displacement": 3.0
  },
  "price": 70000
}
```

```mermaid
classDiagram
    class Car {
        +str brand
        +str model
        +Engine engine
        +float price
    }
    class Engine {
        +int horsepower
        +str fuel_type
        +float displacement
    }
    Car --> Engine : contains
```

---

## Field Validator (`@field_validator`)

Run custom validation logic on a specific field.

```python
from pydantic import BaseModel, field_validator

class Car(BaseModel):
    brand: str
    year: int

    @field_validator("brand")
    @classmethod
    def brand_must_be_capitalized(cls, value):
        if not value[0].isupper():
            raise ValueError("Brand must start with a capital letter")
        return value

    @field_validator("year")
    @classmethod
    def year_not_in_future(cls, value):
        import datetime
        if value > datetime.date.today().year:
            raise ValueError("Year cannot be in the future")
        return value
```

### Flow

```mermaid
flowchart TD
    A[Input: brand='toyota'] --> B[@field_validator brand]
    B --> C{Starts with capital?}
    C -- No --> D[raise ValueError]
    C -- Yes --> E[Return value - validation passes]
```

---

## Model Validator (`@model_validator`)

Runs validation on the **entire model** (cross-field validation) after all field validators pass.

```python
from pydantic import BaseModel, model_validator

class Car(BaseModel):
    price: float
    discount: float
    final_price: float = 0

    @model_validator(mode="after")
    def set_final_price(self):
        if self.discount > self.price:
            raise ValueError("Discount cannot exceed price")
        self.final_price = self.price - self.discount
        return self
```

- `mode="before"` — runs before individual field validators (receives raw input dict)
- `mode="after"` — runs after all fields are validated (receives the model instance)

---

## Computed Fields (`@computed_field`)

Automatically compute a field's value based on other fields. The field is **read-only** (not accepted from the client).

```python
from pydantic import BaseModel, computed_field

class Car(BaseModel):
    brand: str
    model: str

    @computed_field
    @property
    def full_name(self) -> str:
        return f"{self.brand} {self.model}"
```

### Request body expected:

```json
{ "brand": "Toyota", "model": "Camry" }
```

### Response returned:

```json
{ "brand": "Toyota", "model": "Camry", "full_name": "Toyota Camry" }
```

---

## Summary of Validators

```mermaid
flowchart TD
    Input[Raw JSON input] --> FV[@field_validator - per field checks]
    FV --> MV[@model_validator mode=after - cross-field checks]
    MV --> CF[@computed_field - auto-calculate derived fields]
    CF --> Output[Validated Python model object]
```

| Validator                        | When to use                                    |
| -------------------------------- | ---------------------------------------------- |
| `Field(gt=, min_length=)`        | Simple constraint on a single field            |
| `@field_validator`               | Custom logic on one specific field             |
| `@model_validator(mode="after")` | Logic that depends on multiple fields together |
| `@computed_field`                | Derive a new field from existing ones          |
