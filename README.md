# Blinkhut Flash Sale — Backend API

Zero-oversell flash-sale backend built with Python FastAPI, split across `inventory_app.py`, `checkout_app.py`, and `catalog_app.py`, with Docker Compose for PostgreSQL and Redis.

## Live Demo & API Docs
- **Base URL:** https://blinkhut-flash-sale.onrender.com
- **Swagger UI:** https://blinkhut-flash-sale.onrender.com/docs
- **Note:** Free-tier Render instances spin down on inactivity, so the first request may take 30–60 seconds.

## Setup & Run Locally
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` (never commit real secrets).
3. Start local Postgres and Redis (optional):
   ```bash
   docker compose up -d
   ```
4. Run the Inventory Service:
   ```bash
   uvicorn inventory_app:app --host 0.0.0.0 --port 8000
   ```

## Endpoints (Inventory Service)
- `POST /api/eval/setup` — Initialize evaluation stock state
- `POST /api/cart/reserve` — Reserve stock with TTL hold

## Feature Status
- **Working:** FastAPI services structure, Docker Compose config, live Render deployment, interactive Swagger docs (`/docs`).
- **Planned:** Persistent Redis Lua script + PostgreSQL wiring across all services and automated load tests.

## AI Usage Log
- Used AI assistance for scaffolding, debugging Render deployment commands, and drafting documentation (`README.md`, `ARCHITECTURE.md`).
- All code structure, endpoints, and architectural trade-offs were reviewed and verified manually.
-
