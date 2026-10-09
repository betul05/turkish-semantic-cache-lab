from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.api.cache import router as cache_router
from app.config import settings
from app.db.database import create_tables
from app.db.models import CacheEntry  

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield

app = FastAPI(
    title=settings.app_name,
    description="A Turkish semantic caching experiment.",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(cache_router)
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "app": settings.app_name}
