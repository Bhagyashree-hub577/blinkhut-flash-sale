import os
import uuid
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Inventory Service")
STOCK = {}
RESERVATIONS = {}
IDEMPOTENCY = {}
USERS = {}
@app.get("/")
def root():
    return {"status": "ok", "docs": "/docs"}

class EvalSetupPayload(BaseModel):
    store_id: str
    product_id: str
    stock: int
    users: list[str]

class ReservePayload(BaseModel):
    store_id: str
    product_id: str
    qty: int

@app.post("/api/eval/setup")
def eval_setup(payload: EvalSetupPayload):
    if os.getenv("EVAL_MODE", "true").lower() != "true":
        raise HTTPException(status_code=403, detail="Eval mode disabled")
    STOCK[(payload.store_id, payload.product_id)] = payload.stock
    seeded = []
    for u in payload.users:
        token = f"tok_{u}"
        USERS[token] = u
        seeded.append({"id": u, "token": token})
    return {"users": seeded}

@app.post("/api/cart/reserve")
def reserve(payload: ReservePayload, idempotency_key: str | None = Header(default=None)):
    if idempotency_key and idempotency_key in IDEMPOTENCY:
        return IDEMPOTENCY[idempotency_key]
    key = (payload.store_id, payload.product_id)
    current = STOCK.get(key, 0)
    if current < payload.qty:
        raise HTTPException(status_code=409, detail="Sold out")
    STOCK[key] = current - payload.qty
    res_id = str(uuid.uuid4())
    RESERVATIONS[res_id] = {
        "store_id": payload.store_id,
        "product_id": payload.product_id,
        "qty": payload.qty,
        "status": "RESERVED",
    }
    resp = {"reservation_id": res_id}
    if idempotency_key:
        IDEMPOTENCY[idempotency_key] = resp
    return resp
