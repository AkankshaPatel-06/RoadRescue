
from app.routes.service import router as service_router
from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.routes.customer import router as customer_router
from app.routes.mechanic import router as mechanic_router
from app.routes.vehicle import router as vehicle_router

app = FastAPI(
    title="RoadRescue API",
    description="Roadside Assistance Application",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to RoadRescue!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "RoadRescue"
    }


# Register all API routers
app.include_router(auth_router)
app.include_router(customer_router)
app.include_router(mechanic_router)
app.include_router(vehicle_router)
app.include_router(service_router)