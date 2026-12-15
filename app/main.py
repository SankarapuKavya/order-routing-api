
from fastapi import FastAPI

from app.database import Base, engine

from app.routers import (
    drivers,
    trucks,
    orders,
    assignments
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Order Routing API",
    description="API for intelligent driver and truck assignment",
    version="1.0.0"
)


# Register API routers
app.include_router(drivers.router)
app.include_router(trucks.router)
app.include_router(orders.router)
app.include_router(assignments.router)


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "message": "Order Routing API is running"
    }
