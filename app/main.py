from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.repositories.in_memory_device_repository import InMemoryDeviceRepository
from app.routes.devices import router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError


def create_app() -> FastAPI:
    application = FastAPI(title="NetPulse", version="1.0.0")
    application.state.device_repository = InMemoryDeviceRepository()
    application.include_router(router)

    @application.exception_handler(DeviceNotFoundError)
    async def device_not_found(_: Request, exc: DeviceNotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @application.exception_handler(DeviceAlreadyExistsError)
    async def device_already_exists(_: Request, exc: DeviceAlreadyExistsError) -> JSONResponse:
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    return application


app = create_app()
