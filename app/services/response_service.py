def generate_response(query: str) -> str:
    """Return a deterministic mock response for cache experiments."""
    return (
        "Mock yanıt: Bu soru için henüz gerçek bir LLM sağlayıcısı "
        f"bağlanmadı. Gelen soru: {query}"
    )
