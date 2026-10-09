import json
from time import perf_counter
from sqlalchemy.orm import Session
from app.config import settings
from app.db.repository import get_all_entries, save_entry
from app.services.embedding_service import embed_text, cosine_similarity
from app.services.response_service import generate_response

def query_cache(db: Session, query: str) -> dict:
    started_at = perf_counter()
    query_embedding = embed_text(query)
    best_entry = None
    best_similarity = -1.0

    for entry in get_all_entries(db):
        stored_embedding = json.loads(entry.embedding)
        similarity = cosine_similarity(
            query_embedding,
            stored_embedding,
        )

        if similarity > best_similarity:
            best_similarity = similarity
            best_entry = entry

    if (
        best_entry is not None
        and best_similarity >= settings.similarity_threshold
    ):
        return {
            "query": query,
            "response": best_entry.response,
            "cache_hit": True,
            "matched_query": best_entry.query,
            "similarity": round(best_similarity, 4),
            "latency_ms": round(
                (perf_counter() - started_at) * 1000, 2
            ),
        }

    response = generate_response(query)
    save_entry(db, query, response, query_embedding)

    return {
        "query": query,
        "response": response,
        "cache_hit": False,
        "matched_query": None,
        "similarity": round(max(best_similarity, 0.0), 4),
        "latency_ms": round(
            (perf_counter() - started_at) * 1000, 2
        ),
    }
