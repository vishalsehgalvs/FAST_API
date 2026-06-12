# FastAPI — Complete Beginner's Guide

> **No experience needed.** This guide explains everything from scratch, in plain simple English, with real examples you can run right away.

---

## Table of Contents

1. [What is FastAPI?](#1-what-is-fastapi)
2. [How a Web Request Works (Big Picture)](#2-how-a-web-request-works-big-picture)
3. [Installation](#3-installation)
4. [Your First FastAPI App](#4-your-first-fastapi-app)
5. [REST & HTTP Methods](#5-rest--http-methods)
6. [Path Parameters](#6-path-parameters)
7. [Query Parameters](#7-query-parameters)
8. [Validation with Path & Query](#8-validation-with-path--query)
9. [Type Hints in Python](#9-type-hints-in-python)
10. [Pydantic — Data Validation](#10-pydantic--data-validation)
11. [Request Body (POST data)](#11-request-body-post-data)
12. [Responses — JSON, HTML, Cookies](#12-responses--json-html-cookies)
13. [CORS — Allowing Other Origins](#13-cors--allowing-other-origins)
14. [CRUD — Full Example with a Book Store](#14-crud--full-example-with-a-book-store)
15. [WebSockets — Real-Time Two-Way Communication](#15-websockets--real-time-two-way-communication)
16. [Database Connection — Storing Data Permanently](#16-database-connection--storing-data-permanently)

---

## 1. What is FastAPI?

Think of FastAPI as a **restaurant**.

- You (the browser/app) walk in and make a request: _"I want to see all books."_
- The waiter (FastAPI) takes your request, goes to the kitchen (your Python function), and brings back the result.
- Everything happens very fast — that's the "Fast" in FastAPI.

FastAPI is a **Python framework** for building APIs (web services). It is:

- **Fast** — one of the fastest Python frameworks, as quick as Node.js and Go
- **Easy** — you write normal Python functions and FastAPI does the rest
- **Smart** — it automatically creates documentation for your API at `/docs`

### What FastAPI is built on top of

FastAPI doesn't do everything alone. It stands on the shoulders of two other libraries:

```
Your Code
    |
    ▼
FastAPI          ← you write routes/functions here
    |
    ├── Starlette   ← handles the web/HTTP layer (requests, responses)
    └── Pydantic    ← handles data validation (makes sure data is correct)
```

---

## 2. How a Web Request Works (Big Picture)

Before writing code, let's understand the journey of a request:

```
Browser / Client
      |
      |  sends HTTP request  (e.g. GET /hello/Alice)
      ▼
  Uvicorn Server            ← the "door" that listens for incoming requests
      |
      ▼
  FastAPI App               ← the "manager" that decides which function to call
      |
      ▼
  Your Python Function      ← does the actual work
      |
      ▼
  FastAPI converts result   ← turns your dict/list/model into JSON
      |
      ▼
Browser / Client            ← receives the JSON response
```

### What is Uvicorn?

FastAPI has **no built-in server** (unlike Flask). You need **Uvicorn** to run it.
Think of Uvicorn as the **front door** of your app — it listens for visitors and lets them in.

- Uvicorn implements the **ASGI** standard (Asynchronous Server Gateway Interface)
- ASGI replaced the older **WSGI** standard and supports async code, WebSockets, and HTTP/2
- It uses `uvloop` (super fast event loop) and `httptools` (fast HTTP parser) under the hood

---

## 3. Installation

```bash
# Install FastAPI (Starlette and Pydantic come with it automatically)
pip install fastapi

# Install Uvicorn (the server to run your app)
pip install uvicorn
```

---

## 4. Your First FastAPI App

### The simplest possible app

Create a file called `main.py`:

```python
from fastapi import FastAPI

# Step 1: Create the app object — this IS your application
app = FastAPI()

# Step 2: Define a route
# @app.get("/") means:
#   - listen at the URL "/"  (the homepage)
#   - respond to GET requests (what a browser sends when you visit a URL)
@app.get("/")
def root():
    return {"message": "Hello, World!"}
```

### How to start the server

**Option A — from the terminal (most common):**

```bash
uvicorn main:app --reload
```

- `main` = the file name (`main.py`)
- `app` = the variable name of your FastAPI object
- `--reload` = auto-restart when you save a change (great during development)

**Option B — from inside the Python file itself:**

```python
import uvicorn
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
```

Now run it with `python main.py` — no terminal flags needed.

### Free automatic documentation

Once running, visit:

| URL                           | What you get                                    |
| ----------------------------- | ----------------------------------------------- |
| `http://127.0.0.1:8000/`      | Your API response                               |
| `http://127.0.0.1:8000/docs`  | Swagger UI — interactive docs (auto-generated!) |
| `http://127.0.0.1:8000/redoc` | ReDoc — another style of docs                   |

FastAPI generates these docs **for free** — you don't write a single line of documentation code.

### `async` vs normal functions — which to use?

```python
# Normal function — totally fine for most things
@app.get("/hello")
def say_hello():
    return {"msg": "hello"}

# Async function — use when calling databases, external APIs, file reads
@app.get("/hello")
async def say_hello():
    return {"msg": "hello"}
```

If you're unsure, just use a normal `def`. Both work.

---

## 5. REST & HTTP Methods

**REST** (Representational State Transfer) is just a set of rules for how web apps should talk to each other. It uses HTTP **verbs** (methods) to say what you want to do:

```
HTTP Method    What it does          Real-world analogy
─────────────────────────────────────────────────────
GET            Read / fetch data     Looking at a menu
POST           Create new data       Placing a new order
PUT            Update existing data  Changing your order
DELETE         Remove data           Cancelling your order
```

In FastAPI, each method has its own decorator:

```python
@app.get("/items")       # read all items
@app.post("/items")      # create a new item
@app.put("/items/{id}")  # update item with this id
@app.delete("/items/{id}") # delete item with this id
```

> **Key rule:** When you type a URL in a browser address bar, it always sends a **GET** request. If your route is defined with `@app.post(...)` and you visit it in a browser, you'll get `"Method Not Allowed"`.

---

## 6. Path Parameters

A **path parameter** is a variable part of the URL — like the name in `/hello/Alice`.

```
URL:  http://127.0.0.1:8000/hello/Alice
                                   ^^^^^
                             this is the path parameter
```

### Basic example

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/hello/{name}")
def greet(name: str):
    # FastAPI automatically pulls "Alice" out of the URL
    # and passes it to this function as the "name" argument
    return {"message": f"Hello, {name}!"}
```

Visit `http://127.0.0.1:8000/hello/Alice` → `{"message": "Hello, Alice!"}`

### Multiple path parameters

```python
@app.get("/hello/{name}/{age}")
def greet(name: str, age: int):
    return {"name": name, "age": age}
```

Visit `/hello/Alice/25` → `{"name": "Alice", "age": 25}`

FastAPI automatically converts `"25"` (string from URL) to `25` (integer) because you declared `age: int`.

---

## 7. Query Parameters

A **query parameter** is passed after a `?` in the URL.

```
URL:  http://localhost:8000/search?name=Alice&age=25
                                   ^^^^^^^^^^^^^^^^^^
                                   these are query parameters
```

They are key-value pairs joined by `&`.

### Example

```python
@app.get("/search")
def search(name: str, age: int):
    # FastAPI sees "name" and "age" are NOT in the path (/search)
    # so it automatically treats them as query parameters
    return {"name": name, "age": age}
```

Visit `/search?name=Alice&age=25` → `{"name": "Alice", "age": 25}`

### Optional query parameters with defaults

```python
@app.get("/items")
def get_items(skip: int = 0, limit: int = 10):
    # if you don't pass skip or limit, they default to 0 and 10
    return {"skip": skip, "limit": limit}
```

- `/items` → `{"skip": 0, "limit": 10}`
- `/items?skip=5&limit=3` → `{"skip": 5, "limit": 3}`

### Mixing path and query parameters

```python
@app.get("/hello/{name}")
def greet(name: str, age: int):
    # "name" comes from the URL path  →  /hello/Alice
    # "age"  comes from the query     →  ?age=25
    return {"name": name, "age": age}
```

Visit `/hello/Alice?age=25` → `{"name": "Alice", "age": 25}`

---

## 8. Validation with Path & Query

You can add rules to your parameters — FastAPI will **automatically reject** bad values with a helpful error message.

### Validate path parameters with `Path`

```python
from fastapi import FastAPI, Path

app = FastAPI()

@app.get("/hello/{name}/{age}")
def greet(
    name: str = Path(..., min_length=3, max_length=15),
    #           ^^^  "..." means this is required (no default)
    #                min_length / max_length → string must be 3-15 chars long
    age: int = Path(..., ge=1, le=120)
    #                    ge=1   → age must be >= 1
    #                    le=120 → age must be <= 120
):
    return {"name": name, "age": age}
```

If someone visits `/hello/Al/25` (name too short) → FastAPI returns a clear validation error automatically.

### Validate query parameters with `Query`

```python
from fastapi import FastAPI, Path, Query

app = FastAPI()

@app.get("/score/{name}")
def get_score(
    name: str = Path(..., min_length=3, max_length=10),
    percent: float = Query(..., ge=0, le=100)
    #                        ge=0   → must be >= 0
    #                        le=100 → must be <= 100
):
    return {"name": name, "percent": percent}
```

Visit `/score/Alice?percent=150` → FastAPI rejects it: "percent must be <= 100"

### Validation rules cheat sheet

| Rule         | Meaning               | Example                 |
| ------------ | --------------------- | ----------------------- |
| `min_length` | Minimum string length | `min_length=3`          |
| `max_length` | Maximum string length | `max_length=50`         |
| `ge`         | Greater than or equal | `ge=0` (no negatives)   |
| `gt`         | Strictly greater than | `gt=0` (no zero either) |
| `le`         | Less than or equal    | `le=100`                |
| `lt`         | Strictly less than    | `lt=100`                |

---

## 9. Type Hints in Python

FastAPI relies heavily on Python's **type hints**. Understanding them is key.

### What is a type hint?

Python normally doesn't care what type a variable is. Type hints are just a way to _hint_ at the expected type:

```python
# Without type hints — works but fragile
def add(a, b):
    return a + b

# With type hints — clear and FastAPI can validate automatically
def add(a: int, b: int) -> int:
    return a + b
#        ^^^  ^^^   ^^^
#   param types   return type
```

Type hints don't crash your code — they just tell FastAPI (and tools like your editor) what to expect. FastAPI uses them to:

1. Automatically convert types (e.g. `"25"` → `25`)
2. Validate values
3. Generate documentation

---

## 10. Pydantic — Data Validation

**Pydantic** is a library that uses type hints to validate and parse data.
Think of Pydantic as a **strict form** — if you fill it in wrong, it tells you exactly what's wrong.

### Defining a Pydantic model

```python
from pydantic import BaseModel
from typing import List

class Student(BaseModel):
    id: int
    name: str
    subjects: List[str] = []   # optional field, defaults to empty list
```

This defines a "shape" that data must match. Any `Student` object must have an `id` (integer) and a `name` (string).

### Creating and using a model

```python
data = {
    "id": 1,
    "name": "Alice",
    "subjects": ["Math", "Science"]
}

student = Student(**data)      # unpack the dict into the model

print(student)                 # id=1 name='Alice' subjects=['Math', 'Science']
print(student.model_dump())    # {'id': 1, 'name': 'Alice', 'subjects': [...]}
print(student.name)            # Alice
```

### Automatic type coercion

Pydantic is smart — it converts types when it safely can:

```python
data = {"id": "1", "name": "Alice"}   # id is a STRING here
student = Student(**data)
print(type(student.id))   # <class 'int'>  ← Pydantic converted "1" → 1
```

But if you pass something impossible (like `"abc"` for an `int`), it raises a clear error.

### Adding validation rules with `Field`

```python
from pydantic import BaseModel, Field
from typing import List

class Student(BaseModel):
    id: int
    name: str = Field(
        None,                           # default value
        title="Full name of student",   # shows in /docs
        max_length=10                   # name can't be longer than 10 chars
    )
    subjects: List[str] = []
```

---

## 11. Request Body (POST data)

When a client sends data **to** your server (like submitting a form or creating a record), it sends it in the **request body** — not in the URL.

Use `@app.post()` and accept a Pydantic model as the parameter:

### Basic POST example

```python
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

class Student(BaseModel):
    id: int
    name: str
    subjects: List[str] = []

@app.post("/students/")
def add_student(student: Student):
    # FastAPI reads the JSON body, validates it against Student,
    # and passes the result as a Student object
    return student
```

To test this, go to `http://127.0.0.1:8000/docs`, find the POST `/students/` route, and use the "Try it out" button.

### Mixing path, query, and body parameters

```python
from fastapi import FastAPI, Body
from pydantic import BaseModel, Field
from typing import List

app = FastAPI()

class Student(BaseModel):
    id: int
    name: str = Field(None, title="name of student", max_length=10)
    subjects: List[str] = []

@app.post("/students/{college}")
def add_student(college: str, age: int, student: Student):
    # college → from the URL path   /students/MIT
    # age     → from the query string  ?age=20
    # student → from the JSON body
    result = {"college": college, "age": age, **student.model_dump()}
    return result
```

FastAPI figures out automatically where each parameter comes from:

```
┌──────────────────────────────────────┐
│  Where does each parameter come from? │
├──────────────────┬───────────────────┤
│  In the URL path │  path parameter   │  /students/{college}
│  After the ?     │  query parameter  │  ?age=20
│  In JSON body    │  body parameter   │  { "id": 1, "name": ... }
└──────────────────┴───────────────────┘
```

---

## 12. Responses — JSON, HTML, Cookies

### Default: JSON response

FastAPI always returns JSON by default. Any dict, list, or Pydantic model you return gets converted automatically.

```python
@app.get("/data")
def get_data():
    return {"key": "value", "numbers": [1, 2, 3]}
```

### Returning HTML

```python
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()

@app.get("/page/", response_class=HTMLResponse)
def get_page():
    html = """
    <html>
      <body>
        <h1>Hello from FastAPI!</h1>
        <p>This is an HTML response.</p>
      </body>
    </html>
    """
    return HTMLResponse(content=html)
```

### Setting and reading Cookies

A **cookie** is a small piece of data your server stores in the user's browser. Useful for sessions, preferences, etc.

```python
from fastapi import FastAPI, Cookie
from fastapi.responses import JSONResponse

app = FastAPI()

# Route 1: Set a cookie
@app.post("/login/")
def login():
    response = JSONResponse(content={"message": "Logged in!"})
    response.set_cookie(key="username", value="Alice")
    #                   ^^^                    ^^^^^
    #                  cookie name           cookie value (stored in browser)
    return response

# Route 2: Read that cookie back on the next request
@app.get("/profile/")
def profile(username: str = Cookie(None)):
    # FastAPI automatically reads the "username" cookie from the request
    return {"logged_in_as": username}
```

---

## 13. CORS — Allowing Other Origins

**CORS** (Cross-Origin Resource Sharing) is a browser security rule.

**The problem:** If your frontend app is at `http://localhost:3000` and your API is at `http://localhost:8000`, the browser will **block** the request by default because they are on different ports (different "origins").

**The fix:** Tell your FastAPI app which origins are allowed to talk to it.

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# List the frontend URLs that are allowed to call this API
allowed_origins = [
    "http://localhost:3000",    # your React/Vue/etc frontend
    "http://localhost:8080",
    "https://myapp.com",        # your production frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,   # allow cookies to be sent
    allow_methods=["*"],      # allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],      # allow all headers
)

@app.get("/")
def root():
    return {"message": "CORS is set up!"}
```

```
Without CORS:
  Frontend (port 3000) → API (port 8000)  ✗  BLOCKED by browser

With CORS middleware:
  Frontend (port 3000) → API (port 8000)  ✓  ALLOWED
```

---

## 14. CRUD — Full Example with a Book Store

**CRUD** stands for the four basic operations every app needs:

```
C — Create   → POST   → add a new book
R — Read     → GET    → get one or all books
U — Update   → PUT    → change a book's details
D — Delete   → DELETE → remove a book
```

Here's a complete working example using an in-memory list as a simple "database":

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Our "database" — just a list in memory
# (data resets every time you restart the server)
books_db = []

# Define what a Book looks like
class Book(BaseModel):
    id: int
    title: str
    author: str
    publisher: str


# ── CREATE ──────────────────────────────────────────────────
@app.post("/books")
def add_book(book: Book):
    books_db.append(book.model_dump())
    return {"message": "Book added!", "book": book}


# ── READ ALL ─────────────────────────────────────────────────
@app.get("/books")
def get_all_books():
    return books_db


# ── READ ONE ─────────────────────────────────────────────────
@app.get("/books/{book_id}")
def get_book(book_id: int):
    for book in books_db:
        if book["id"] == book_id:
            return book
    # If not found, return a 404 error (standard HTTP "not found" code)
    raise HTTPException(status_code=404, detail="Book not found")


# ── UPDATE ───────────────────────────────────────────────────
@app.put("/books/{book_id}")
def update_book(book_id: int, updated_book: Book):
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            books_db[index] = updated_book.model_dump()
            return {"message": "Book updated!", "book": updated_book}
    raise HTTPException(status_code=404, detail="Book not found")


# ── DELETE ───────────────────────────────────────────────────
@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book["id"] == book_id:
            books_db.pop(index)
            return {"message": f"Book {book_id} deleted."}
    raise HTTPException(status_code=404, detail="Book not found")
```

### How to test it

1. Start the server: `uvicorn main:app --reload`
2. Open `http://127.0.0.1:8000/docs`
3. You'll see all 5 routes ready to try in the browser — no extra tools needed!

### Full request-response flow

```
Client sends:  POST /books  with body { "id":1, "title":"Python 101", ... }
                   |
                   ▼
        FastAPI validates body against Book model (Pydantic)
                   |
            ┌──────┴──────┐
       valid?             invalid?
            |                  |
            ▼                  ▼
    add_book() runs      422 Unprocessable Entity
            |            (automatic error from FastAPI)
            ▼
    appended to books_db
            |
            ▼
    returns {"message": "Book added!", "book": {...}}
```

---

## Quick Reference Card

```
FastAPI Cheat Sheet
───────────────────────────────────────────────────────
Install:         pip install fastapi uvicorn
Run:             uvicorn main:app --reload
Docs:            http://127.0.0.1:8000/docs

Route types:
  @app.get("/path")          ← browser visits / read data
  @app.post("/path")         ← send new data
  @app.put("/path/{id}")     ← update existing data
  @app.delete("/path/{id}")  ← remove data

Parameters:
  /hello/{name}              ← path parameter (in URL)
  /hello?name=Alice          ← query parameter (after ?)
  JSON body                  ← Pydantic model as function arg

Validation:
  Path(..., ge=1, le=100)    ← validate path param
  Query(..., min_length=3)   ← validate query param
  Field(None, max_length=10) ← validate model field

Responses:
  return {"key": "value"}    ← auto JSON response
  return HTMLResponse(html)  ← HTML response
  response.set_cookie(...)   ← set a cookie
  raise HTTPException(404)   ← return an error
───────────────────────────────────────────────────────
```

---

## 15. WebSockets — Real-Time Two-Way Communication

### What is a WebSocket?

Normal HTTP is like sending a **letter** — you send a request, wait for a reply, and the connection closes. That's it. You have to send another letter to get more data.

A **WebSocket** is like a **phone call** — once connected, both sides can talk to each other at any time, back and forth, without hanging up and calling again.

```
Normal HTTP (half-duplex):
  Client → sends request  → Server
  Client ← gets response  ← Server
  (connection closes, done)

WebSocket (full-duplex):
  Client ←──── open connection ────→ Server
  Client → sends message at any time → Server
  Client ← receives message any time ← Server
  Client ← receives message any time ← Server
  Client → sends message             → Server
  (stays open until one side closes it)
```

### When to use WebSockets

| Use HTTP for...             | Use WebSocket for...     |
| --------------------------- | ------------------------ |
| Loading a webpage           | Live chat app            |
| Fetching a list of products | Real-time notifications  |
| Submitting a form           | Live sports scores       |
| Logging in                  | Multiplayer game updates |
| One-time data fetch         | Stock price ticker       |

### How WebSocket works under the hood

1. Client sends a normal HTTP request with a special header: `Upgrade: websocket`
2. Server agrees and "upgrades" the connection
3. Now both sides can send messages freely over the same TCP connection
4. Either side can close it at any time

```
Browser                          FastAPI Server
   |                                   |
   |── HTTP request (Upgrade: ws) ────►|
   |◄── 101 Switching Protocols ───────|
   |                                   |
   |══════ WebSocket connection ═══════|  ← stays open
   |                                   |
   |── "Hello!" ──────────────────────►|
   |◄── "Hi back!" ────────────────────|
   |── "How are you?" ────────────────►|
   |◄── "All good!" ────────────────── |
   |                                   |
   |── close ──────────────────────── ►|
```

### FastAPI WebSocket — Simple Echo Example

An **echo server** just sends back whatever you send to it. Great starting point.

**Install dependency first:**

```bash
pip install websockets
```

**server: `main.py`**

```python
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse

app = FastAPI()

# ── A simple HTML page with a chat-style UI ──────────────────
html = """
<!DOCTYPE html>
<html>
<head><title>WebSocket Demo</title></head>
<body>
    <h2>WebSocket Echo Test</h2>

    <input id="message" type="text" placeholder="Type something..." />
    <button onclick="sendMessage()">Send</button>

    <ul id="log"></ul>

    <script>
        // Open a WebSocket connection to our FastAPI server
        var ws = new WebSocket("ws://localhost:8000/ws");

        // When we receive a message from the server, show it
        ws.onmessage = function(event) {
            var item = document.createElement("li");
            item.textContent = "Server says: " + event.data;
            document.getElementById("log").appendChild(item);
        };

        function sendMessage() {
            var input = document.getElementById("message");
            ws.send(input.value);   // send to server
            var item = document.createElement("li");
            item.textContent = "You sent: " + input.value;
            document.getElementById("log").appendChild(item);
            input.value = "";
        }
    </script>
</body>
</html>
"""

# Route 1: serve the HTML page
@app.get("/")
def get_page():
    return HTMLResponse(html)

# Route 2: the actual WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()          # step 1 — accept the connection

    while True:                       # keep listening forever
        data = await websocket.receive_text()   # wait for a message from client
        await websocket.send_text(f"Echo: {data}")  # send it back
```

**Run it:**

```bash
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000` in your browser → type anything → the server echoes it back instantly, no page reload needed.

### Multi-client Chat Room Example

A step up — multiple users connected at the same time, and every message is broadcast to everyone:

```python
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List

app = FastAPI()

# A simple "manager" that keeps track of all connected users
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)   # add to the room

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)   # remove from the room

    async def broadcast(self, message: str):
        # Send the message to every connected user
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/chat/{username}")
async def chat(websocket: WebSocket, username: str):
    await manager.connect(websocket)
    await manager.broadcast(f"🟢 {username} joined the chat")

    try:
        while True:
            message = await websocket.receive_text()
            await manager.broadcast(f"{username}: {message}")

    except WebSocketDisconnect:
        # This runs when a user closes their browser tab
        manager.disconnect(websocket)
        await manager.broadcast(f"🔴 {username} left the chat")
```

Connect from two browser tabs:

- `ws://localhost:8000/chat/Alice`
- `ws://localhost:8000/chat/Bob`

When Alice sends a message, Bob sees it instantly — and vice versa.

---

## 16. Database Connection — Storing Data Permanently

So far, all examples stored data in a Python list — it disappears when you restart the server. A real app needs a **database**.

### The simple picture

```
Your App (FastAPI)
       |
       |  SQL queries
       ▼
   SQLite / PostgreSQL / MySQL   ← the actual database (file or server)
       |
       ▼
   Data saved to disk permanently
```

### Option A — SQLite with SQLAlchemy (beginner-friendly, no setup needed)

**SQLite** is a file-based database — no separate server to install. Perfect for learning and small apps.
**SQLAlchemy** is a Python library that lets you talk to databases using Python objects instead of raw SQL.

```bash
pip install sqlalchemy
```

**Full working example — a simple Notes app:**

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from typing import List

app = FastAPI()

# ── 1. Connect to the database ───────────────────────────────
# "sqlite:///./notes.db" means: create a file called notes.db
# in the current folder. The /// means relative path.
DATABASE_URL = "sqlite:///./notes.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# SessionLocal is a "factory" — every request gets its own session
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class all our database models will inherit from
Base = declarative_base()


# ── 2. Define the database table as a Python class ───────────
class NoteDB(Base):
    __tablename__ = "notes"          # this becomes the table name in SQLite

    id     = Column(Integer, primary_key=True, index=True)
    title  = Column(String, nullable=False)
    body   = Column(String, nullable=False)

# Create the table in the database file (runs once on startup)
Base.metadata.create_all(bind=engine)


# ── 3. Pydantic model for request/response validation ────────
class NoteIn(BaseModel):
    title: str
    body: str

class NoteOut(BaseModel):
    id: int
    title: str
    body: str

    class Config:
        from_attributes = True    # lets Pydantic read SQLAlchemy objects


# ── 4. Helper — get a fresh database session per request ─────
def get_db():
    db = SessionLocal()
    try:
        yield db          # give the session to the route function
    finally:
        db.close()        # always close it when done, even if an error happens


# ── 5. Routes ─────────────────────────────────────────────────
from fastapi import Depends

@app.post("/notes/", response_model=NoteOut)
def create_note(note: NoteIn, db: Session = Depends(get_db)):
    # Depends(get_db) means: FastAPI will call get_db() and pass the
    # result here as "db" — we don't have to do it manually
    db_note = NoteDB(title=note.title, body=note.body)
    db.add(db_note)       # stage the new record
    db.commit()           # save it to the database file
    db.refresh(db_note)   # reload it so we get the auto-assigned id
    return db_note

@app.get("/notes/", response_model=List[NoteOut])
def get_all_notes(db: Session = Depends(get_db)):
    return db.query(NoteDB).all()

@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(NoteDB).filter(NoteDB.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.query(NoteDB).filter(NoteDB.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return {"message": f"Note {note_id} deleted"}
```

### How the pieces fit together

```
POST /notes/  { "title": "Buy milk", "body": "2 litres" }
       |
       ▼
  Pydantic validates the request body (NoteIn)
       |
       ▼
  get_db() opens a database session
       |
       ▼
  NoteDB object created and saved to notes.db file
       |
       ▼
  Returns the saved note with its auto-assigned ID (NoteOut)
       |
       ▼
  { "id": 1, "title": "Buy milk", "body": "2 litres" }
```

### Option B — PostgreSQL (for production apps)

When you're ready to move to a real database server, just change one line:

```python
# SQLite (local file — for learning/small apps)
DATABASE_URL = "sqlite:///./myapp.db"

# PostgreSQL (real server — for production)
DATABASE_URL = "postgresql://username:password@localhost:5432/mydb"
#                            ^^^^^^^^  ^^^^^^^^  ^^^^^^^^^  ^^^^^ ^^^^^^
#                            db user   password   host      port  db name
```

Everything else in your code stays exactly the same — SQLAlchemy handles the difference.

### Key concepts summary

| Concept           | What it is                                | Analogy                   |
| ----------------- | ----------------------------------------- | ------------------------- |
| `engine`          | Connection to the database                | The road to the database  |
| `Session`         | A single "conversation" with the database | One shopping trip         |
| `Base`            | Parent class for all table definitions    | A blank table template    |
| `Depends(get_db)` | FastAPI injects the session for you       | Auto-filling a form field |
| `db.commit()`     | Save changes permanently                  | Hitting "Save"            |
| `db.rollback()`   | Undo unsaved changes                      | Hitting "Undo"            |

FastAPI doesnt come with any built-in server application. To run FastAPI app, you need an ASGI server called uvicorn, so install the same too, using pip3 installer.

The first step in creating a FastAPI app is to declare the application object of FastAPI class.
This app object is the main point of interaction of the application with the client browser. The uvicorn server uses this object to listen to clients request.

The next step is to create path operation. Path is a URL which when visited by the client invokes visits a mapped URL to one of the HTTP methods, an associated function is to be executed. We need to bind a view function to a URL and the corresponding HTTP method. For example, the index() function corresponds to / path with get operation.
The function returns a JSON response, however, it can return dict, list, str, int, etc. It can also return Pydantic models.
FastAPI uses Swagger UI to produce this documentation.
Unlike the Flask framework, FastAPI doesnt contain any built-in development server. Hence we need Uvicorn. It implements ASGI standards and is lightning fast. ASGI stands for Asynchronous Server Gateway Interface.

The WSGI (Web Server Gateway Interface the older standard) compliant web servers are not suitable for asyncio applications. Python web frameworks (such as FastAPI) implementing ASGI specifications provide high speed performance, comparable to web apps built with Node and Go.

Uvicorn uses uvloop and httptools libraries. It also provides support for HTTP/2 and WebSockets, which cannot be handled by WSGI. uvloop id similar to the built-in asyncio event loop. httptools library handles the http protocols.
The --reload option enables the debug mode so that any changes in app.pywill be automatically reflected and the display on the client browser will be automatically refreshed. In addition, the following command-line options may be used.

Starting Uvicorn Server Programmatically
Instead of starting Uvicorn server from command line, it can be launched programmatically also.

main.py
In the Python code, call uvicorn.run() method, using any of the parameters listed above −

import uvicorn
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
async def index():
return {"message": "Hello World"}

if **name** == "**main**":
uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

FastAPI makes extensive use of the Type hinting feature made available in Pythons version 3.5 onwards. As a matter of fact, Python is known to be a dynamically typed language. It also happens to be Pythons distinct feature. In a Python code, a variable need not be declared to be belonging to a certain type, and its type is determined dynamically by the instantaneous value assigned to it. Pythons interpreter doesnt perform type checks and hence it is prone to runtime exceptions.
Pythons new type hinting feature helps in prompting the user with the expected type of the parameters to be passed. This is done by adding a colon and data type after the parameter. Well redefine the division() function as follows −
Note that while calling the function, Python hints at the expected type of each parameter to be passed. However, this doesnt prevent the TypeError from appearing if an incompatible value is passed. You will have to use a static type checker such as MyPy to check for compatibility before running.

Just as the formal parameters in the functions definition, it is possible to provide type hint for a functions return value. Just before the colon symbol in the functions definition statement (after which the function block starts) add an arrow (->) and the type.

RElational State Transfer (REST) is a software architectural style. REST defines how the architecture of a web application should behave. It is a resource based architecture where everything that the REST server hosts, (a file, an image, or a row in a table of a database), is a resource, having many representations.

Architectural Constraints
REST recommends certain architectural constraints.

Uniform interface

Statelessness

Client-server

Cacheability

Layered system

Code on demand

Advantages of REST Constraints
REST constraints has the following advantages −

Scalability

Simplicity

Modifiability

Reliability

Portability

Visibility

REST uses HTTP verbs or methods for the operation on the resources. The POST, GET, PUT and DELETE methods perform respectively CREATE, READ, UPDATE and DELETE operations respectively.

Modern web frameworks use routes or endpoints as a part of URL instead of file-based URLs. This helps the user to remember the application URLs more effectively. In FastAPI, it is termed a path. A path or route is the part of the URL trailing after the first /.

For example, in the following URL,

http://localhost:8000/hello/TutorialsPoint
the path or the route would be

/hello/TutorialsPoint
In FastAPI, such a path string is given as a parameter to the operation decorator. The operation here refers to the HTTP verb used by the browser to send the data. These operations include GET, PUT, etc. The operation decorator (for example, @app.get("/")) is immediately followed by a function that is executed when the specified URL is visited.Here, ("/") is the path, get is the operation, @app.get("/") is the path operation decorator, and the index() function just below it is termed as path operation function.
The async keyword in the functions definition tells FastAPI that it is to be run asynchronously i.e. without blocking the current thread of execution. However, a path operation function can be defined without the async prefix also.

This decorated function returns a JSON response. Although it can return almost any of Pythons objects, it will be automatically converted to JSON. Further in this tutorial, we shall see how such a function returns Pydantic model objects.

The URLs endpoint or path can have one or more variable parameters. They can be accepted by using Pythons string formatting notation. In the above example URL http://localhost:8000/hello/TutorialsPoint, the last value may change in every client request. This variable parameter can be accepted in a variable as defined in the path and passed to the formal parameters defined in the function bound to the operation decorator.

You can use Pythons type hints for the parameters of the function to be decorated. In this case, define name as str and age as int : def hello(name:str,age:int):

Query Parameters
A classical method of passing the request data to the server is to append a query string to the URL. Assuming that a Python script (hello.py) on a server is executed as CGI, a list of key-value pairs concatenated by the ampersand (&) forms the query string, which is appended to the URL by putting a question mark (?) as a separator. For example −

http://localhost/cgi-bin/hello.py?name=Ravi&age=20
The trailing part of the URL, after (?), is the query string, which is then parsed by the server-side script for further processing.

As mentioned, the query string is a list of parameter=value pairs concatenated by & symbol. FastAPI automatically treats the part of the endpoint which is not a path parameter as a query string and parses it into parameters and its values. These parameters are passed to the function below the operation decorator.

You can use Pythons type hints for the parameters of the function to be decorated. In this case, define name as str and age as int ->def hello(name:str,age:int):

It is possible to apply validation conditions on path parameters as well as query parameters of the URL. In order to apply the validation conditions on a path parameter, you need to import the Path class. In addition to the default value of the parameter, you can specify the maximum and minimum length in the case of a string parameter ->import path , def hello(name: str = Path(...,min_length=3,max_length=15)):
gt − greater than

ge − greater than or equal

lt − less than

le − less than or equal

Validation on Query Parameters
The query parameters can also have the validation rules applied to them. You have to specify them as the part of arguments of Query class constructor.

Let us add a query parameter called percent in the above function and apply the validation rules as ge=0 (i.e., greater then equal to 0) and lt=100 (less than or equal to 100)
from fastapi import FastAPI, Path, Query
@app.get("/hello/{name}/{age}")
async def hello(\*, name: str=Path(...,min_length=3 ,
max_length=10), \
 age: int = Path(..., ge=1, le=100), \
 percent:float=Query(..., ge=0, le=100)):
return {"name": name, "age":age}

Pydantic
Pydantic is a Python library for data parsing and validation. It uses the type hinting mechanism of the newer versions of Python (version 3.6 onwards) and validates the types during the runtime. Pydantic defines BaseModel class. It acts as the base class for creating user defined models.

from typing import List
from pydantic import BaseModel
class Student(BaseModel):
id: int
name :str
subjects: List[str] = []

usgae of pydantic :
from typing import List
from pydantic import BaseModel

class Student(BaseModel):
id: int
name :str
subjects: List[str] = []

data = {
'id': 1,
'name': 'Ravikumar',
'subjects': ["Eng", "Maths", "Sci"],
}

s1=Student(\*\*data)

print(s1)

print(s1.model_dump())

Pydantic also contains a Field class to declare metadata and validation rules for the model attributes. First modify the Student class to apply Field type on "name" attribute as follows
from typing import List
from pydantic import BaseModel

class Student(BaseModel):
id: int
name :str
subjects: List[str] = []

data = {
'id': 1,
'name': 'Ravikumar',
'subjects': ["Eng", "Maths", "Sci"],
}

s1=Student(\*\*data)

print(s1)

print(s1.model_dump())

Pydantic will automatically get the data types converted whenever possible. For example, even if the id key in the dictionary is assigned a string representation of a number (such as '123'), it will coerce it into an integer. But whenever not possible, an exception will be raised.

Pydantic also contains a Field class to declare metadata and validation rules for the model attributes. First modify the Student class to apply Field type on "name" attribute as follows

from typing import List
from pydantic import BaseModel, Field

class Student(BaseModel):
id: int
name :str = Field(None, title="The description of the item", max_length=10)
subjects: List[str] = []

We shall now use the Pydantic model object as a request body of the clients request. As mentioned earlier, we need to use POST operation decorator for the purpose.

from fastapi import FastAPI
from typing import List
from pydantic import BaseModel, Field

app = FastAPI()

class Student(BaseModel):
id: int
name :str = Field(None, title="name of student", max_length=10)
subjects: List[str] = []

@app.post("/students/")
async def student_data(s1: Student):
return s1

As it can be seen, the student_data() function is decorated by @app.post() decorator having the URL endpoint as "/students/". It receives an object of Student class as Body parameter from the clients request. To test this route, start the Uvicorn server and open the Swagger UI documentation in the browser by visiting http://localhost:8000/docs

The documentation identifies that "/students/" route is attached with student_data() function with POST method. Under the schemas section the Student model will be listed.

from fastapi import FastAPI, Body
from typing import List
from pydantic import BaseModel, Field

app = FastAPI()

class Student(BaseModel):
id: int
name :str = Field(None, title="name of student", max_length=10)
subjects: List[str] = []

@app.post("/students/{college}")
async def student_data(college:str, age:int, student:Student):
retval={"college":college, "age":age, \*\*student.model_dump()}
return retval

By default, FastAPI renders a JSON response to the client. However, it can be cast to a HTML response. For this purpose, FastAPI has HTMLResponse class defined in fastapi.responses module. We need to add response_class as an additional parameter to operation decorator, with HTMLResponse object as its value.

from fastapi.responses import HTMLResponse
from fastapi import FastAPI

app = FastAPI()

@app.get("/hello/")
async def hello():
ret='''

   <html>
   <body>
   <h2>Hello World!</h2>
   </body>
   </html>
   '''
   return HTMLResponse(content=ret)

from fastapi import FastAPI, Cookie
from fastapi.responses import JSONResponse

app = FastAPI()

@app.post("/cookie/")
def create_cookie():
content = {"message": "cookie set"}
response = JSONResponse(content=content)
response.set_cookie(key="username", value="admin")
return response

@app.get("/readcookie/")
async def read_cookie(username: str = Cookie(None)):
return {"username": username}

Cross-Origin Resource Sharing (CORS) is a situation when a frontend application that is running on one client browser tries to communicate with a backend through JavaScript code, and the backend is in a different "origin" than the frontend. The origin here is a combination of protocol, domain name, and port numbers. As a result, http://localhost and https://localhost have different origins.

If the browser with a URL of one origin sends a request for the execution of JavaScript code from another origin, the browser sends an OPTIONS HTTP request.

If the backend authorizes the communication from this different origin by sending the appropriate headers it will let the JavaScript in the frontend send its request to the backend. For that, the backend must have a list of "allowed origins".

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

origins = [
"http://192.168.211.:8000",
"http://localhost",
"http://localhost:8080",
]

app.add_middleware(
CORSMiddleware,
allow_origins=origins,
allow_credentials=True,
allow_methods=["*"],
allow_headers=["*"],
)

@app.get("/")
async def main():
return {"message": "Hello World"}

The REST architecture uses HTTP verbs or methods for the operation on the resources. The POST, GET, PUT and DELETE methods perform respectively CREATE, READ, UPDATE and DELETE operations respectively.

In the following example, we shall use a Python list as an in-memory database and perform the CRUD operations on it. First, let us set up a FastAPI app object and declare a Pydantic model called Book.

from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()
data = []
class Book(BaseModel):
id: int
title: str
author: str
publisher: str
An object of this model is populated using the @app.post() decorator and it is appended to the list of books (data is declared for the list of books)

@app.post("/book")
def add_book(book: Book):
data.append(book.dict())
return data
