from fastapi import FastAPI

app = FastAPI(title="Catalog Service")
CATALOG = {}

@app.get("/api/stores/{store_id}/products")
def list_products(store_id: str):
    return CATALOG.get(store_id, [])