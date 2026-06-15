# ──────────────────────────────────────────────────────────────────────────────
# groceries.py
#
# This file is the main API for a simple Grocery List app.
# It lets you add, view, and delete grocery items.
# All data is stored in Redis — a super-fast in-memory database.
#
# How Redis is used here:
#   - Each item gets a unique numeric ID (like a ticket number).
#   - Item details (name, quantity) are saved under the key "item_id:<id>".
#   - A separate lookup table "item_name_to_id" maps item names → their IDs
#     so we can quickly find an item by name without scanning everything.
# ──────────────────────────────────────────────────────────────────────────────

import redis
from fastapi import FastAPI, HTTPException

from models import ItemPayload


# ── App setup ─────────────────────────────────────────────────────────────────

# Create the FastAPI application instance.
app = FastAPI()

# Connect to the local Redis server.
# host="0.0.0.0" means it listens on all network interfaces (useful in Docker).
# port=6379 is the default Redis port.
# db=0 is just the first database slot Redis provides (it has 16 by default).
# decode_responses=True means Redis returns normal Python strings instead of raw bytes.
redis_client = redis.StrictRedis(
    host="0.0.0.0",
    port=6379,
    db=0,
    decode_responses=True,
)


# ── Add an item ────────────────────────────────────────────────────────────────
# POST /items/{item_name}/{quantity}
#
# Adds a new grocery item or increases the quantity if it already exists.
# Example call: POST /items/apples/5  → adds 5 apples
@app.post("/items/{item_name}/{quantity}")
def add_item(item_name: str, quantity: int) -> dict[str, ItemPayload]:

    # You can't add zero or negative items — that makes no sense.
    if quantity <= 0:
        raise HTTPException(status_code=400, detail="Quantity must be greater than 0.")

    # Check whether this item name already has an ID in our lookup table.
    item_id_str: str | None = redis_client.hget("item_name_to_id", item_name)

    if item_id_str is not None:
        # Item already exists — just add more to its quantity.
        item_id = int(item_id_str)
        redis_client.hincrby(f"item_id:{item_id}", "quantity", quantity)

    else:
        # Brand-new item — give it a fresh auto-incremented ID.
        # Redis INCR keeps a running counter under the key "item_ids".
        item_id: int = redis_client.incr("item_ids")

        # Save all item details as a Redis hash (like a tiny dictionary).
        redis_client.hset(
            f"item_id:{item_id}",
            mapping={
                "item_id": item_id,
                "item_name": item_name,
                "quantity": quantity,
            },
        )

        # Also save the name → ID mapping so we can look up by name later.
        redis_client.hset("item_name_to_id", item_name, item_id)

    return {
        "item": ItemPayload(item_id=item_id, item_name=item_name, quantity=quantity)
    }


# ── Get a single item by its ID ────────────────────────────────────────────────
# GET /items/{item_id}
#
# Returns all details of one item using its numeric ID.
# Example call: GET /items/1  → returns whatever item has ID 1
@app.get("/items/{item_id}")
def list_item(item_id: int) -> dict[str, dict[str, str]]:

    # Make sure the item actually exists before trying to return it.
    if not redis_client.hexists(f"item_id:{item_id}", "item_id"):
        raise HTTPException(status_code=404, detail="Item not found.")

    # hgetall returns everything stored under that Redis hash key.
    return {"item": redis_client.hgetall(f"item_id:{item_id}")}


# ── Get all items ──────────────────────────────────────────────────────────────
# GET /items
#
# Returns every grocery item currently in the list.
@app.get("/items")
def list_items() -> dict[str, list[ItemPayload]]:

    items: list[ItemPayload] = []

    # Pull the full name → ID mapping table from Redis.
    stored_items: dict[str, str] = redis_client.hgetall("item_name_to_id")

    for name, id_str in stored_items.items():
        item_id: int = int(id_str)

        # Fetch the item name (skip this item if somehow it's missing).
        item_name_str: str | None = redis_client.hget(f"item_id:{item_id}", "item_name")
        if item_name_str is None:
            continue  # Something's wrong with this entry — skip it safely.
        item_name: str = item_name_str

        # Fetch the quantity (default to 0 if the field is missing).
        item_quantity_str: str | None = redis_client.hget(f"item_id:{item_id}", "quantity")
        item_quantity: int = int(item_quantity_str) if item_quantity_str is not None else 0

        items.append(
            ItemPayload(item_id=item_id, item_name=item_name, quantity=item_quantity)
        )

    return {"items": items}


# ── Delete an entire item by its ID ────────────────────────────────────────────
# DELETE /items/{item_id}
#
# Completely removes an item from the grocery list.
# Example call: DELETE /items/1  → removes the item with ID 1
@app.delete("/items/{item_id}")
def delete_item(item_id: int) -> dict[str, str]:

    if not redis_client.hexists(f"item_id:{item_id}", "item_id"):
        raise HTTPException(status_code=404, detail="Item not found.")

    # Look up the item's name so we can also clean up the name → ID table.
    item_name: str | None = redis_client.hget(f"item_id:{item_id}", "item_name")

    # Remove the name from the lookup table.
    redis_client.hdel("item_name_to_id", f"{item_name}")

    # Remove all details stored under this item's ID.
    redis_client.delete(f"item_id:{item_id}")

    return {"result": "Item deleted."}


# ── Remove some quantity of an item ───────────────────────────────────────────
# DELETE /items/{item_id}/{quantity}
#
# Reduces the quantity of an item. If you remove all of it (or more than what's
# left), the item itself gets deleted from the list entirely.
# Example call: DELETE /items/1/3  → removes 3 units from item ID 1
@app.delete("/items/{item_id}/{quantity}")
def remove_quantity(item_id: int, quantity: int) -> dict[str, str]:

    if not redis_client.hexists(f"item_id:{item_id}", "item_id"):
        raise HTTPException(status_code=404, detail="Item not found.")

    # Get how many units of this item we currently have.
    item_quantity_str: str | None = redis_client.hget(f"item_id:{item_id}", "quantity")
    existing_quantity: int = int(item_quantity_str) if item_quantity_str is not None else 0

    if existing_quantity <= quantity:
        # We're removing all (or more) than what's left — just delete the item.
        item_name: str | None = redis_client.hget(f"item_id:{item_id}", "item_name")
        redis_client.hdel("item_name_to_id", f"{item_name}")
        redis_client.delete(f"item_id:{item_id}")
        return {"result": "Item deleted."}

    else:
        # Still some left — just subtract the requested amount.
        redis_client.hincrby(f"item_id:{item_id}", "quantity", -quantity)
        return {"result": f"{quantity} items removed."}

