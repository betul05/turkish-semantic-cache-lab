import json
from pathlib import Path
from app.config import settings
from app.db.database import SessionLocal, create_tables
from app.db.models import CacheEntry
from app.services.cache_service import query_cache
from app.services.embedding_service import embed_text
from app.services.metrics_service import calculate_metrics

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT_DIR / "data" / "test_queries.json"
RESULTS_PATH = ROOT_DIR / "data" / "evaluation_results.json"
THRESHOLDS = [0.70, 0.80, 0.90]

def load_queries() -> list[str]:
    """Load and flatten queries from the evaluation dataset."""
    with DATA_PATH.open("r", encoding="utf-8") as file:
        dataset = json.load(file)
    return [
        query
        for category in dataset
        for query in category["queries"]
    ]

def evaluate_threshold(
    threshold: float,
    queries: list[str],
) -> dict:
    """Evaluate cache behavior using a single similarity threshold."""
    settings.similarity_threshold = threshold
    db = SessionLocal()
    try:
        db.query(CacheEntry).delete(
            synchronize_session=False
        )
        db.commit()
        results = [
            query_cache(db, query)
            for query in queries
        ]
        return {
            "threshold": threshold,
            **calculate_metrics(results),
        }
    finally:
        db.close()

def main() -> None:
    """Run the evaluation and save the results."""
    create_tables()
    queries = load_queries()

    if not queries:
        raise ValueError("The evaluation dataset is empty.")

    print("Loading the embedding model...")
    embed_text("Evaluation warm-up query")
    reports = [
        evaluate_threshold(threshold, queries)
        for threshold in THRESHOLDS
    ]

    print("\nSemantic Cache Evaluation")
    print("-" * 88)
    print(
        f"{'Threshold':<12}"
        f"{'Hits':<8}"
        f"{'Misses':<9}"
        f"{'Hit Rate':<12}"
        f"{'Avg (ms)':<14}"
        f"{'Median (ms)':<14}"
    )
    print("-" * 88)

    for report in reports:
        print(
            f"{report['threshold']:<12.2f}"
            f"{report['cache_hits']:<8}"
            f"{report['cache_misses']:<9}"
            f"{report['cache_hit_rate_percent']:<12.2f}"
            f"{report['average_latency_ms']:<14.2f}"
            f"{report['median_latency_ms']:<14.2f}"
        )

    with RESULTS_PATH.open("w", encoding="utf-8") as file:
        json.dump(reports, file, ensure_ascii=False, indent=2)

    print(f"\nResults saved to: {RESULTS_PATH}")

if __name__ == "__main__":
    main()
