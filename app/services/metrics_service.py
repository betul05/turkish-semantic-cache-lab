from statistics import mean, median

def calculate_metrics(results: list[dict]) -> dict:
    """Calculate cache performance metrics from query results."""
    if not results:
        return {
            "query_count": 0,
            "cache_hits": 0,
            "cache_misses": 0,
            "cache_hit_rate_percent": 0.0,
            "average_latency_ms": 0.0,
            "median_latency_ms": 0.0,
        }
    cache_hits = sum(
        1 for result in results if result["cache_hit"]
    )
    cache_misses = len(results) - cache_hits
    latencies = [
        result["latency_ms"] for result in results
    ]
    return {
        "query_count": len(results),
        "cache_hits": cache_hits,
        "cache_misses": cache_misses,
        "cache_hit_rate_percent": round(
            cache_hits / len(results) * 100, 2
        ),
        "average_latency_ms": round(mean(latencies), 2),
        "median_latency_ms": round(median(latencies), 2),
    }
