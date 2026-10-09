import pytest
from app.services.embedding_service import cosine_similarity

def test_identical_vectors_have_similarity_one():
    vector = [1.0, 0.0, 0.0]
    assert cosine_similarity(vector, vector) == pytest.approx(1.0)

def test_orthogonal_vectors_have_similarity_zero():
    first = [1.0, 0.0]
    second = [0.0, 1.0]
    assert cosine_similarity(first, second) == pytest.approx(0.0)

def test_different_dimensions_raise_error():
    with pytest.raises(ValueError):
        cosine_similarity([1.0, 0.0], [1.0, 0.0, 0.0])
