# pylint: disable=redefined-outer-name, unused-argument
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.responses import JSONResponse

from app.api.controllers.ranking_controller import ranking_router
from app.config.app_settings import AppSettings
from app.services.logging.logger_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.settings = AppSettings.get()
    logger.info("App started")
    yield
    logger.info("App stopped")


def register_routes(app: FastAPI):
    app.include_router(ranking_router)


def create_app() -> FastAPI:
    app = FastAPI(lifespan=lifespan, title=AppSettings.get().title)
    register_routes(app)
    return app


app = create_app()


@app.get("/health")
def health():
    return JSONResponse(content={"status": "ok"}, status_code=200)
