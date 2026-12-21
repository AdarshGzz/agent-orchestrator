from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import  setup_logging,get_logger

setup_logging()
logger = get_logger(__name__)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)


@app.on_event("startup")
async def startup_event():
    logger.info("Agent Orchestrator API started")

@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }