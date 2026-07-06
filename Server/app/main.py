import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.chat import router as chat_router
from app.core.config import settings
from app.core.logging import setup_logging

logger = logging.getLogger(__name__)

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(settings.log_level)
    logger.info("Clinical Workflow Automation Agent started")
    yield
    logger.info("Clinical Workflow Automation Agent shutting down")


app = FastAPI(
    title="Clinical Workflow Automation Agent",
    lifespan=lifespan,
)

app.include_router(chat_router)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
def chat_page():
    return FileResponse(FRONTEND_DIR / "index.html")
