import hashlib
import hmac
import os
import time
import uuid
from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

app = FastAPI(title="Checkout Service")
ORDERS = {}
IDEMPOTENCY = {}
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "whsec_aiopen_r2_test")

class CheckoutPayload(BaseModel):
    reservation_id: str

@app.post("/api/checkout")
def checkout(payload: CheckoutPayload, idempotency_key: str | None = Header(default=None)):
    if idempotency_key and idempotency_key in IDEMPOTENCY:
        return IDEMPOTENCY[idempotency_key]
    order_id = str(uuid.uuid4())
    order = {"id": order_id, "reservation_id": payload.reservation_id, "status": "PENDING"}
    ORDERS[order_id] = order
    if idempotency_key:
        IDEMPOTENCY[idempotency_key] = order
    return order

@app.post("/api/payments/webhook")
async def payment_webhook(request: Request, x_signature: str | None = Header(default=None)):
    raw_body = await request.body()
    if not x_signature:
        raise HTTPException(status_code=401, detail="Missing signature")
    parts = dict(item.split("=", 1) for item in x_signature.split(",") if "=" in item)
    ts = parts.get("t")
    sig = parts.get("v1")
    if not ts or not sig:
        raise HTTPException(status_code=401, detail="Invalid signature format")
    if abs(int(time.time()) - int(ts)) > 300:
        raise HTTPException(status_code=401, detail="Stale webhook")
    signed_payload = f"{ts}.".encode() + raw_body
    expected = hmac.new(WEBHOOK_SECRET.encode(), signed_payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, sig):
        raise HTTPException(status_code=401, detail="Invalid signature")
    data = await request.json()
    order_id = data.get("order_id")
    if order_id in ORDERS:
        ORDERS[order_id]["status"] = "CONFIRMED"
    return {"ok": True}

@app.get("/api/orders/{order_id}")
def get_order(order_id: str):
    if order_id not in ORDERS:
        raise HTTPException(status_code=404, detail="Order not found")
    return ORDERS[order_id]