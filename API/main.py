# =============================================================================
# main.py — FastAPI Learning Demo
#
# This file demonstrates core FastAPI concepts step by step:
#   1. Basic GET route (homepage)
#   2. Path parameters  — variables inside the URL  e.g. /hello/Alice
#   3. Path + query parameters together            e.g. /hello/Alice?age=25
#   4. Path parameter validation using Path()
#   5. Pydantic model as a POST request body
#
# HOW TO RUN:
#   uvicorn main:app --reload
#
# Then open:
#   http://127.0.0.1:8000/       → homepage
#   http://127.0.0.1:8000/docs   → interactive Swagger UI (auto-generated)
# =============================================================================

import uvicorn
from fastapi import FastAPI, Path
from pydantic import BaseModel, Field
from typing import List

# Create the FastAPI application object.
# This is the heart of the app — Uvicorn uses this to handle all requests.
app = FastAPI(
    title="FastAPI Learning Demo",
    description="A beginner-friendly demo covering routes, parameters, validation and Pydantic models.",
    version="1.0.0"
)


# -----------------------------------------------------------------------------
# 1. ROOT ROUTE — basic homepage
#    Visit: http://127.0.0.1:8000/
# -----------------------------------------------------------------------------
@app.get("/")
def root():
    """Return a simple welcome message. This is the homepage of the API."""
    return {"message": "Welcome to FastAPI!"}


# -----------------------------------------------------------------------------
# 2. PATH PARAMETER — variable part of the URL
#    Visit: http://127.0.0.1:8000/hello/Alice
#    FastAPI pulls "Alice" from the URL and passes it to the function.
# -----------------------------------------------------------------------------
@app.get("/hello/{name}")
def greet(name: str):
    """
    Greet a user by name.
    - name: taken directly from the URL path
    """
    return {"message": f"Hello, {name}!"}


# -----------------------------------------------------------------------------
# 3. PATH + QUERY PARAMETERS together
#    Visit: http://127.0.0.1:8000/hello/Alice/25
#    "name" comes from the path, "age" also from the path here.
#    Both are type-hinted so FastAPI auto-converts and validates them.
# -----------------------------------------------------------------------------
@app.get("/hello/{name}/{age}")
def greet_with_age(name: str, age: int):
    """
    Greet a user by name and age.
    - name: string, from the URL path
    - age:  integer, from the URL path (FastAPI converts "25" → 25 automatically)
    """
    return {"name": name, "age": age}


# -----------------------------------------------------------------------------
# 4. PATH PARAMETER VALIDATION using Path()
#    Visit: http://127.0.0.1:8000/user/Alice
#    Rules: name must be between 3 and 15 characters long.
#    FastAPI rejects invalid values with a helpful error — no extra code needed.
# -----------------------------------------------------------------------------
@app.get("/user/{name}")
def get_user(
    name: str = Path(
        ...,                  # "..." means this field is required (no default)
        min_length=3,         # name must be at least 3 characters
        max_length=15,        # name must be no longer than 15 characters
        description="The user's name (3–15 characters)"
    )
):
    """
    Fetch a user by name with validation.
    Returns a 422 error automatically if the name doesn't meet the rules.
    """
    return {"name": name}


# -----------------------------------------------------------------------------
# 5. PYDANTIC MODEL — accepting structured JSON data in a POST request
#    The client sends JSON in the request body; FastAPI validates it
#    against the Student model automatically.
#
#    Test via: http://127.0.0.1:8000/docs → POST /students/ → Try it out
# -----------------------------------------------------------------------------

class Student(BaseModel):
    """
    Represents a student record.
    Pydantic validates that:
      - id    is an integer
      - name  is a string no longer than 10 characters
      - subjects is a list of strings (defaults to empty list if not provided)
    """
    id: int
    name: str = Field(
        ...,
        title="Student's full name",
        max_length=10
    )
    subjects: List[str] = []   # optional — defaults to empty list


@app.post("/students/")
async def add_student(student: Student):
    """
    Accept a new student record sent as JSON in the request body.
    FastAPI reads the body, validates it against the Student model,
    and returns the parsed object back to confirm what was received.
    """
    return {
        "message": "Student added successfully!",
        "student": student
    }


# -----------------------------------------------------------------------------
# PROGRAMMATIC SERVER START (optional)
# If you run this file directly with  `python main.py`
# it starts Uvicorn without needing a terminal command.
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)