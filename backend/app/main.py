from fastapi import FastAPI

from app.routes.auth import router as auth_router

app = FastAPI(
    title="RoadRscue API",
    description="RoadSide Assistance Application",
    version="1.0.0"
)

@app.get("/")
def home():
    return{
        "message": "Welcome to RoadRescue!",
        "status": "Running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "aplication": "RoadRescue"
    }

app.include_router(auth_router)