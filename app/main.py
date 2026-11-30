from fastapi import FastAPI

from app.routes.devices import router as devices_router

app = FastAPI(
    title="NetPulse Network Monitoring API",
    description="A small layered monitoring API with in-memory device and alert storage.",
    version="1.0.0",
)
app.include_router(devices_router)
