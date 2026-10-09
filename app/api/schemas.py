from pydantic import BaseModel, Field

class CacheQueryRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)

class CacheQueryResponse(BaseModel):
    query: str
    response: str
    cache_hit: bool
    matched_query: str | None
    similarity: float
    latency_ms: float
