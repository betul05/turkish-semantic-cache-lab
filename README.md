# Turkish Semantic Cache Lab

A lightweight semantic caching experiment for Turkish natural-language queries.

This project explores how embedding-based similarity matching can reuse previously generated responses for semantically similar queries. It provides a FastAPI endpoint, SQLite-based cache storage, automated tests, and a threshold evaluation script.

## Features

- Turkish query embeddings using `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- Cosine similarity for semantic matching
- Configurable similarity threshold
- SQLite persistence for cached queries and responses
- FastAPI endpoint with interactive Swagger documentation
- Automated tests for similarity calculations and cache behavior
- Evaluation across multiple similarity thresholds
- Cache hit rate and latency metrics

## Architecture

```text
Client
  |
  v
FastAPI endpoint
  |
  v
Cache service
  |
  +--> Embedding service
  |      |
  |      v
  |   Sentence Transformer
  |
  +--> Cache repository
  |      |
  |      v
  |   SQLite database
  |
  +--> Response service
         |
         v
      Mock response
```

## Technology Stack

- Python 3.11+
- FastAPI
- SQLAlchemy
- SQLite
- Sentence Transformers
- NumPy
- Pytest

## Project Structure

```text
turkish-semantic-cache-lab/
├── app/
│   ├── api/
│   ├── db/
│   ├── services/
│   ├── config.py
│   └── main.py
├── data/
│   ├── test_queries.json
│   └── evaluation_results.json
├── scripts/
│   └── run_evaluation.py
├── tests/
│   ├── test_cache.py
│   └── test_similarity.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd turkish-semantic-cache-lab
```

### 2. Create and activate a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

The default configuration uses SQLite and the multilingual MiniLM embedding model.

### 5. Start the API

```bash
python -m uvicorn app.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

```text
GET /health
```

Submit a query:

```http
POST /cache/query
Content-Type: application/json
```

```json
{
  "query": "Python nedir?"
}
```

The response includes the query, generated or cached response, cache-hit status, matched query, similarity score, and measured latency.

## How Semantic Caching Works

1. The incoming query is converted into an embedding vector.
2. The vector is compared with embeddings stored in the cache.
3. The cache entry with the highest cosine similarity is selected.
4. If the similarity reaches the configured threshold, its response is reused.
5. Otherwise, a new response is generated and stored.

The default similarity threshold is `0.80`.

## Evaluation

Run the evaluation script from the project root:

```bash
python -m scripts.run_evaluation
```

The script evaluates thresholds of `0.70`, `0.80`, and `0.90` using the same set of 15 queries. Aggregate results are saved to `data/evaluation_results.json`.

### Initial Results

| Threshold | Queries | Cache Hits | Cache Misses | Hit Rate |
|---:|---:|---:|---:|---:|
| 0.70 | 15 | 5 | 10 | 33.33% |
| 0.80 | 15 | 4 | 11 | 26.67% |
| 0.90 | 15 | 1 | 14 | 6.67% |

These results are an initial local experiment, not a comprehensive benchmark. The hit rate decreases as the similarity threshold increases in this dataset.

Latency measurements can vary with model initialization, hardware, and runtime conditions. The current experiment reports local cache-processing latency; it does not measure savings against a real LLM API.

## Current Limitations

- The response generator currently returns mock responses; no external LLM is connected.
- The evaluation dataset is small and intended for experimentation.
- Cache hits are evaluated by similarity threshold, not by a comprehensive semantic correctness benchmark.
- The experiment does not yet measure real LLM cost savings or end-to-end latency improvements.
- Similarity thresholds require further calibration using representative Turkish queries.

## Running Tests

```bash
python -m pytest -q
```

The tests cover cosine similarity, query validation, cache misses, repeated queries, similar queries, and unrelated queries.

## Future Improvements

- Integrate an optional LLM provider.
- Evaluate semantic match correctness with labeled query pairs.
- Compare threshold settings using precision, recall, and hit rate.
- Add per-query evaluation traces and repeated benchmark runs.
- Compare cache-enabled and cache-disabled latency and cost.
- Explore routing and semantic caching strategies for multiple models.

## License

A license has not been selected yet.
