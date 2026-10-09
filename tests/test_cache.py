import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db.database import Base, get_db
from app.db.models import CacheEntry
import app.services.cache_service as cache_service

@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )

    Base.metadata.create_all(bind=engine)
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    def fake_embed_text(query: str) -> list[float]:
        normalized = query.lower()
        if "python" in normalized:
            return [1.0, 0.0]
        return [0.0, 1.0]

    monkeypatch.setattr(
        cache_service,
        "embed_text",
        fake_embed_text,
    )

    monkeypatch.setattr(
        cache_service,
        "generate_response",
        lambda query: f"Test yanıtı: {query}",
    )

    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()

def test_first_query_is_cache_miss(client):
    response = client.post(
        "/cache/query",
        json={"query": "Python nedir?"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert data["matched_query"] is None
    assert data["response"] == "Test yanıtı: Python nedir?"

def test_repeated_query_is_cache_hit(client):
    query = {"query": "Python nedir?"}
    first_response = client.post("/cache/query", json=query)
    second_response = client.post("/cache/query", json=query)
    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json()["cache_hit"] is False
    assert second_response.json()["cache_hit"] is True
    assert second_response.json()["matched_query"] == "Python nedir?"

def test_similar_query_reuses_cached_response(client):
    client.post(
        "/cache/query",
        json={"query": "Python nedir?"},
    )

    response = client.post(
        "/cache/query",
        json={"query": "Python programlama dili"},
    )

    data = response.json()
    assert response.status_code == 200
    assert data["cache_hit"] is True
    assert data["matched_query"] == "Python nedir?"
    assert data["similarity"] == pytest.approx(1.0)

def test_unrelated_query_does_not_reuse_cached_response(client):
    client.post(
        "/cache/query",
        json={"query": "Python nedir?"},
    )
    response = client.post(
        "/cache/query",
        json={"query": "Hava durumu nasıl?"},
    )
    data = response.json()
    assert response.status_code == 200
    assert data["cache_hit"] is False
    assert data["matched_query"] is None

