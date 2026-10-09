import json
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.models import CacheEntry

def get_all_entries(db: Session) -> list[CacheEntry]:
    statement = select(CacheEntry).order_by(CacheEntry.id)
    return list(db.scalars(statement).all())

def save_entry(
    db: Session,
    query: str,
    response: str,
    embedding: list[float],
) -> CacheEntry:
    entry = CacheEntry(
        query=query,
        response=response,
        embedding=json.dumps(embedding),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry
