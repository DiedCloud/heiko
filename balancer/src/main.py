from contextlib import asynccontextmanager
from typing import AsyncIterator

import uvicorn
from fastapi import FastAPI, status
from fastapi.responses import RedirectResponse
from starlette.middleware.cors import CORSMiddleware

from src.common.di_container import di
from src.config import Settings, settings
from src.controller.routing.config_router import config_router
from src.controller.routing.health_router import health_router
from src.controller.routing.ingress_router import ingress_router
from src.controller.routing.task_router import task_router
from src.controller.routing.worker_router import worker_router


def create_app(app_settings: Settings | None = None) -> FastAPI:
    actual_settings = app_settings or settings

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        di.register_resources(actual_settings)
        _app.state.di = di
        yield
        di.unregister_resources()

    app = FastAPI(title="Balancer", version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router)
    app.include_router(config_router)
    app.include_router(ingress_router)
    app.include_router(worker_router)
    app.include_router(task_router)

    @app.get("/", include_in_schema=False)
    def redirect_to_redoc() -> RedirectResponse:
        return RedirectResponse(url="/redoc", status_code=status.HTTP_303_SEE_OTHER)

    return app


app = create_app()


def run() -> None:
    current_settings = Settings()
    uvicorn.run(
        "src.main:app",
        host=current_settings.host,
        port=current_settings.port,
        reload=current_settings.reload,
    )


if __name__ == "__main__":
    run()
