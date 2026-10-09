from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.api.schemas import CacheQueryRequest, CacheQueryResponse
from app.db.database import get_db
from app.services.cache_service import query_cache

router = APIRouter(prefix="/cache", tags=["Semantic Cache"])
@router.post("/query", response_model=CacheQueryResponse)
def ask_cache(
    payload: CacheQueryRequest,
    db: Session = Depends(get_db),
):
    return query_cache(db, payload.query)
