# Blinkhut Flash Sale — Architecture

## Overview
Modular backend designed for flash-sale traffic spikes, split into three FastAPI services:
- `inventory_app.py`: Stock setup and cart reservation endpoints (`POST /api/eval/setup`, `POST /api/cart/reserve`).
- `checkout_app.py`: Order flow, idempotency handling, and payment webhook verification.
- `catalog_app.py`: Catalog reads and product metadata.

## System Diagram (High-Level)
Client / Evaluator
    |
    v
FastAPI Inventory Service (Live on Render: /docs)
    |
    +--> Target Production Store: Redis (Atomic Lua Script + TTL Reservation Holds)
    +--> Target Durable Store: PostgreSQL (Orders, Idempotency Keys, Outbox Events)

## Data Flow & Concurrency
- **Live Deployment**: `inventory_app.py` runs on Render (`/docs`) using in-memory structures for quick evaluation.
- **Target Production Design**:
  - **Redis**: Single-step check-and-decrement using a Lua script with TTL expiry keys.
  - **PostgreSQL**: Conditional `UPDATE ... WHERE available >= qty` plus durable order records and idempotency keys.
  - **Docker Compose**: Local orchestration for app services, Postgres, and Redis.

## Trade-offs & Limitations
- In-memory `STOCK` dictionary is not safe against multi-worker race conditions under heavy concurrency.
- Render free tier spins down after inactivity, causing a cold-start delay on the first request.
- Next steps: wire persistent Redis and PostgreSQL across all three services and add automated load tests.
-
