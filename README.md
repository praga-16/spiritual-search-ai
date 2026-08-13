# Spiritual AI Search — Project Documentation

> Source of truth: the repository code, configuration, dependency manifest, resources, and local Qdrant metadata reviewed on 2026-08-12. Statements marked **Not currently implemented / Not found in the repository** are deliberate; they are not inferred features.

## Table of contents

1. [Project overview](#1-project-overview)
2. [High-level architecture](#2-high-level-architecture)
3. [Complete project structure](#3-complete-project-structure)
4. [Application entry point](#4-application-entry-point)
5. [API documentation](#5-api-documentation)
6. [Search request flow](#6-search-request-flow)
7. [Query processing](#7-query-processing)
8. [Embedding system and 1024-dimensional vectors](#8-embedding-system-and-1024-dimensional-vectors)
9. [Qdrant architecture](#9-qdrant-architecture)
10. [MySQL architecture and article repository](#10-mysql-architecture-and-article-repository)
11. [Hybrid search and ranking](#11-hybrid-search-and-ranking)
12. [Response builder](#12-response-builder)
13. [Analytics, clicks, and suggestions](#13-analytics-clicks-and-suggestions)
14. [Transliteration](#14-transliteration)
15. [Indexing, daily indexing, and background processing](#15-indexing-daily-indexing-and-background-processing)
16. [Configuration and dependencies](#16-configuration-and-dependencies)
17. [Error handling, logging, and health](#17-error-handling-logging-and-health)
18. [Performance, scalability, and concurrent users](#18-performance-scalability-and-concurrent-users)
19. [Deployment and security](#19-deployment-and-security)
20. [Limitations, roadmap, and code quality](#20-limitations-roadmap-and-code-quality)
21. [Sequences, data flow, and examples](#21-sequences-data-flow-and-examples)
22. [Troubleshooting, setup, and API testing](#22-troubleshooting-setup-and-api-testing)
23. [Executive summary](#23-executive-summary)

## 1. Project overview

### In simple terms

**Spiritual AI Search** is a search API for active spiritual-content articles. A visitor submits a query, such as `murugan`; the API tries to understand its meaning with an AI embedding model, also searches article text for literal matches, combines both result sets, and returns article links and metadata. It also records searches and clicks and provides title suggestions.

### Technical description

The project is a Python/FastAPI service backed by MySQL and Qdrant. MySQL (`web_content_gen`) is the article source of truth and supports keyword search. SentenceTransformers loads BAAI BGE-M3 on CPU to convert a query or prepared article text into a 1,024-value vector. Qdrant stores vectors and a small metadata payload for semantic similarity retrieval. A weighted ranker merges Qdrant and MySQL results by `refid`.

The apparent users are API clients/front-end search experiences and administrators operating the indexing workers. End-user authentication, user roles, and a UI are **Not currently implemented / Not found in the repository**.

### Technology stack

| Area | Implemented technology | Evidence |
| --- | --- | --- |
| API | FastAPI 0.115.0, Pydantic 2.9.2, Uvicorn 0.30.6 | `app/main.py`, `app/api/`, `requirements.txt` |
| Relational data | MySQL via SQLAlchemy 2.0.36 and PyMySQL 1.1.1 | `app/database.py`, `app/repositories/` |
| Vector search | Qdrant client 1.15.1 | `app/services/vector_db.py` |
| Embeddings | SentenceTransformers 3.0.1, `BAAI/bge-m3`, Transformers, PyTorch | `app/services/embedding.py` |
| Content parsing | BeautifulSoup with XML parser | `app/services/parser.py` |
| Scheduler | APScheduler `BlockingScheduler` | `app/scheduler/scheduler.py` |

## 2. High-level architecture

```mermaid
flowchart LR
    C[Client] --> R[FastAPI routes\napp/api/routes.py]
    R --> SS[SearchService]
    SS --> QP[QueryProcessor]
    QP --> TS[Dictionary TransliterationService]
    SS --> HS[HybridSearch]
    HS --> ES[EmbeddingService]
    ES --> BGE[BGE-M3\nSentenceTransformer]
    HS --> QR[Qdrant / spiritual_articles]
    HS --> KR[KeywordRepository]
    KR --> MYSQL[(MySQL)]
    SS --> RS[RankingService]
    SS --> AS[AnalyticsService]
    AS --> MYSQL
    SS --> RB[ResponseBuilder]
    RB --> C

    MYSQL --> IW[Full/Daily Index Worker]
    IW --> XP[XMLParser]
    XP --> DB[DocumentBuilder]
    DB --> ES
    ES --> QR
    SCH[Standalone APScheduler] --> IW
```

Responsibilities:

| Component | Responsibility | File(s) |
| --- | --- | --- |
| FastAPI/router | Exposes health, search, click, and suggestion HTTP endpoints. | `app/main.py`, `app/api/routes.py` |
| Schemas | Validates request payloads and documents selected response shapes. | `app/api/schemas.py` |
| SearchService | Orchestrates processing, retrieval, ranking, analytics, and response conversion. | `app/services/search_service.py` |
| QueryProcessor | Space normalization, lowercasing, dictionary transliteration. | `app/services/query_processor.py` |
| EmbeddingService/BGE-M3 | Lazily loads and invokes the semantic embedding model. | `app/services/embedding.py` |
| Qdrant/VectorDB | Creates, queries, retrieves, counts, deletes, and upserts vector points. | `app/services/vector_db.py` |
| MySQL repositories | Read article data; keyword/suggestion lookup; write analytics and schedule logs. | `app/repositories/*.py` |
| RankingService | Merges candidates by `refid`, calculates weighted score, filters/sorts. | `app/services/ranking_service.py` |
| ResponseBuilder | Converts ranker dictionaries to the declared response envelope. | `app/services/response_builder.py` |
| Workers/scheduler | Intended offline indexing and nightly scheduling. | `app/workers/`, `app/scheduler/scheduler.py` |

## 3. Complete project structure

```text
spiritual-search-ai/
├── app/
│   ├── main.py                    FastAPI entry point
│   ├── config.py                  hard-coded configuration
│   ├── database.py                SQLAlchemy engine/session factory
│   ├── api/
│   │   ├── routes.py              four API endpoints
│   │   └── schemas.py             Pydantic request/response models
│   ├── models/
│   │   ├── article.py             indexing Article dataclass
│   │   └── search_result.py       unused SearchResult dataclass
│   ├── repositories/              MySQL/Qdrant persistence adapters
│   ├── resources/
│   │   ├── transliteration.json   dictionary lookup data
│   │   └── vocabulary.json        unused vocabulary data
│   ├── scheduler/scheduler.py     standalone scheduled daily worker
│   ├── services/                  business/search/indexing services
│   └── workers/                   full and daily index entry scripts
├── qdrant_storage/                local Qdrant metadata; no collection data found
├── qdrant_storage.tar.gz          archive; not read by application code
├── requirements.txt               pinned dependencies
└── README.md                      empty
```

### File dependency map

| Path | Main contents | Depends on | Used by |
| --- | --- | --- | --- |
| `app/main.py` | `app = FastAPI(...)` | API router | ASGI server |
| `app/api/routes.py` | `health`, `search`, `click`, `suggest` | schemas; search/analytics/suggestion services | `main.py` |
| `app/api/schemas.py` | `SearchRequest`, `SearchResult`, `SearchResponse`, `ClickRequest`, suggestion/health schemas | Pydantic | routes/OpenAPI |
| `app/services/search_service.py` | `SearchService.search` | processor, hybrid, ranker, analytics, response builder | `/search` |
| `app/services/hybrid_search.py` | `HybridSearch.search` | embedder, search repository, keyword repository | search service |
| `app/services/embedding.py` | class-cached BGE-M3 model | SentenceTransformers/Torch | hybrid and workers |
| `app/services/vector_db.py` | `VectorDB` | Qdrant client/config | search/related repositories |
| `app/services/ranking_service.py` | weighted reranking | candidate result objects | search service |
| `app/services/response_builder.py` | response mapping | ranker dicts | search service |
| `app/services/parser.py` | XML-to-`Article` parser | BeautifulSoup, Article | workers |
| `app/services/document_builder.py` | search document builder | `Transliterator` | workers; currently broken |
| `app/services/transliteration_service.py` | dictionary loader/converter | JSON resource | query processor |
| `app/services/transliterator.py` | IndicTrans2 inference method | Transformers/Torch | document builder; incompatible call |
| `app/services/analytics_service.py` | timer and analytics calls | analytics repository | routes/search service |
| `app/services/suggestion_service.py` | suggestion validation/dedupe | suggestion repository | `/suggest` |
| `app/repositories/article_repository.py` | article SQL methods | database engine | workers |
| `app/repositories/keyword_repository.py` | MySQL `LIKE` search | database engine | hybrid search |
| `app/repositories/search_repository.py` | Qdrant wrapper | VectorDB | hybrid/workers |
| `app/repositories/analytics_repository.py` | analytics inserts | database engine | analytics service |
| `app/repositories/suggestion_repository.py` | title suggestions SQL | database engine | suggestion service |
| `app/repositories/index_repository.py` | `indexing_status` checkpoint methods | database engine | no callers found |
| `app/repositories/related_repository.py` | vector retrieval/search | VectorDB | no callers found |
| `app/repositories/scheduler_repository.py` | scheduler log insert | database engine | daily worker |
| `app/workers/full_index_worker.py` | full indexing `run()` | articles/parser/builder/embedder/Qdrant | direct script execution |
| `app/workers/daily_index_worker.py` | intended latest-100 reindex | same plus missing email service | scheduler; import currently fails |
| `app/scheduler/scheduler.py` | 00:10 cron registration/start | daily worker | direct script execution |

Empty package initializers exist in `app/models/__init__.py` and `app/repositories/__init__.py`. No `app/__init__.py` is present; Python namespace-package imports are used. `app/services/language_service.py` contains an unused Tamil/ASCII detector.

## 4. Application entry point

`app/main.py` initializes `FastAPI(title="Spiritual AI Search", version="1.0")` and calls `app.include_router(router)`. There are no route prefixes, tags, middleware, lifespan hooks, startup handlers, shutdown handlers, CORS configuration, or custom exception handlers.

The code itself is started by an ASGI server such as:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

This command is a conventional invocation based on the actual ASGI object; a packaged start script is **Not currently implemented / Not found in the repository**. The FastAPI process does not start the scheduler or create/index the Qdrant collection.

## 5. API documentation

### `GET /health`

Purpose: returns static application identity and a UTC timestamp.

Parameters/request body: none. Response model is not attached despite `HealthResponse` existing in schemas.

```json
{
  "status": "healthy",
  "service": "Spiritual Search AI",
  "version": "1.0.0",
  "timestamp": "2026-08-12T10:00:00.000000"
}
```

It checks only that this handler ran. MySQL, Qdrant, and BGE-M3 availability are **Not currently implemented / Not checked**.

### `POST /search`

Purpose: hybrid semantic/keyword article search. Request schema validation: `query` is required, 1–500 characters; `top_k` defaults to 20 and is 1–100.

```bash
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query":"murugan","top_k":20}'
```

Declared response (`SearchResponse`):

```json
{
  "count": 1,
  "results": [{
    "refid": 123,
    "cn_id": 45,
    "title": "Example title",
    "category": "",
    "deeplink": "https://example.invalid/article/123",
    "language": "ta",
    "image": "",
    "score": 0.72
  }]
}
```

The JSON is illustrative only: values originate in MySQL/Qdrant. Invalid payloads produce FastAPI/Pydantic 422 validation errors. Retrieval failures are logged then re-raised, normally yielding FastAPI’s default 500 response. See [Response builder](#12-response-builder) for an implementation mismatch that makes actual `score` zero and `language` empty.

### `POST /click`

Purpose: record a client-reported click. `query` is 1–500 characters, `refid` must be greater than zero, and `position` must be at least one.

```bash
curl -X POST http://localhost:8000/click \
  -H "Content-Type: application/json" \
  -d '{"query":"murugan","refid":123,"position":1}'
```

Success response:

```json
{"message":"Click logged successfully"}
```

The endpoint has no response model. Analytics errors are swallowed by `AnalyticsService`, so this message can be returned even when insertion fails.

### `GET /suggest`

Purpose: return article-title suggestions for a query string.

```bash
curl "http://localhost:8000/suggest?query=mu"
```

`query` is a plain required FastAPI query parameter, not a Pydantic field with explicit length constraints. The service strips/reduces whitespace; values shorter than two characters return an empty list.

```json
{"suggestions":["Murugan Temple","Murugan ..."]}
```

On repository errors the service logs the exception and returns `{"suggestions":[]}`. Framework validation errors are 422.

## 6. Search request flow

```text
Client query
  → POST /search validation
  → SearchService timer
  → QueryProcessor: trim/condense/lowercase/dictionary conversion
  → HybridSearch
      → BGE-M3 query embedding → Qdrant similarity candidates
      → MySQL LIKE candidates
  → RankingService: merge by refid, score, filter, sort
  → AnalyticsService: insert search_logs (best effort)
  → ResponseBuilder
  → JSON response
```

`SearchService` is created globally when `app/api/routes.py` imports. Its `QueryProcessor` therefore loads the transliteration dictionary at application import time. BGE-M3 is loaded only on the first embedding request, not at application startup.

## 7. Query processing

`QueryProcessor.process()` in `app/services/query_processor.py` returns an empty string for falsy input; API validation normally prevents an empty `/search` query. Otherwise it:

1. applies `strip().split()` and joins with one space;
2. lowercases;
3. replaces each whitespace-delimited token if it has an exact key in `transliteration.json`.

For `murugan`, it becomes lowercase `murugan`, then is converted to the dictionary’s Tamil value if that JSON mapping is loaded. That final processed string is used for both BGE-M3 and MySQL keyword search. There are no aliases beyond the JSON mapping, no fuzzy normalization, and no use of `vocabulary.json`.

## 8. Embedding system and 1024-dimensional vectors

`EmbeddingService.get_model()` in `app/services/embedding.py` stores the model in class variable `_model`. On its first call it creates `SentenceTransformer("BAAI/bge-m3", device="cpu")`; later calls reuse it in the same Python process. `torch.set_num_threads(8)` is set at import. GPU selection is **Not currently implemented**.

`HybridSearch` calls `model.encode(query, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)`. Index workers call the same model for document lists with `batch_size=32`.

BGE-M3 converts text into the embedding; Qdrant stores that vector and searches it. They are distinct responsibilities.

### Why 1,024 dimensions?

`VECTOR_SIZE = 1024` in `app/config.py` matches the configured BGE-M3 embedding shape. An embedding is a numeric representation such as `[0.01, -0.04, …]` containing 1,024 values. Qdrant requires every point/query vector in a collection to have the configured length; a 768-value or 1,536-value vector would be rejected for this collection. The repository does not contain a runtime dimension assertion beyond Qdrant’s own validation.

## 9. Qdrant architecture

`VectorDB` connects to `QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT, check_compatibility=False)` in `app/services/vector_db.py`. The configured collection is `spiritual_articles`, cosine distance, and size 1,024.

Supported methods: `create_collection`, `upsert_batch`, `search`, `count`, `delete_collection`, and `get_point`. An upsert uses article `refid` as Qdrant point ID, so an upsert with the same ID replaces/updates that point. Payload fields are `refid`, `cn_id`, `title`, `deeplink`, `lang`, `category`, and `image`.

Qdrant is used because it is a purpose-built vector engine rather than forcing MySQL to calculate high-dimensional cosine similarity. Qdrant normally provides vector indexing/search internally, rather than application code scanning every vector; however, custom HNSW parameters are **Not currently configured in this repository**, and exact Qdrant server/index settings cannot be confirmed here.

The checked-in `qdrant_storage` has metadata but no collection directory. The application does not use the archive or configure this storage location, so a running Qdrant service and collection must be provisioned separately.

## 10. MySQL architecture and article repository

`app/database.py` constructs `mysql+pymysql://...` from hard-coded config and creates a SQLAlchemy engine with `pool_pre_ping=True`, `pool_recycle=3600`, `pool_size=10`, `max_overflow=20`, and `future=True`. `SessionLocal`/`get_db()` exist, but the repositories use `engine.connect()` or `engine.begin()` directly; no route depends on `get_db()`.

Referenced tables: `web_content_gen`, `search_logs`, `search_clicks`, `indexing_status`, and `scheduler_logs`. SQL schema/migrations/index definitions are **Not found in the repository**.

MySQL retains article XML/text and is the source of truth. Qdrant retains searchable vectors and copied payload metadata. Analytics remains in MySQL.

### ArticleRepository methods

All methods are in `app/repositories/article_repository.py`; active listing filters `stat='A'`.

| Method | Query behavior/use |
| --- | --- |
| `count()` | `COUNT(*)` of active articles. No caller found. |
| `get_batch(offset, limit)` | Active rows ordered ascending `refid`, `LIMIT/OFFSET`; suitable for paged initial indexing but no caller found. |
| `get_after_refid(last_refid, limit)` | Active rows where `refid > :last_refid`, ascending, limited; suitable for checkpoints but no caller found. |
| `get_new_articles(limit)` | Latest active rows by descending `refid`, limited; daily worker uses default 100. It does not compare a checkpoint. |
| `get_by_refid(refid)` | One row for any `refid`, without an active-status filter. No caller found. |
| `get_all_articles()` | All active rows ascending by `refid`; full worker uses it. |

Selected article columns are `refid`, `cn_id`, `cn_title`, `xml_content`, `deeplink`, and `lang`. `IndexRepository` has `get_last_refid`/`save_last_refid` against `indexing_status`, but it is unused. Thus incremental indexing based on last `refid` is **Not currently implemented**, despite supporting repository methods existing.

## 11. Hybrid search and ranking

### Hybrid retrieval

Semantic path: processed query → BGE-M3 normalized NumPy vector → Qdrant `query_points(..., with_payload=True)`.

Keyword path: `KeywordRepository.search()` runs parameterized MySQL SQL against active `web_content_gen` rows where converted `cn_title` or `share_text` `LIKE '%processed query%'`, ordered by newest `refid`, limited by requested `top_k`.

The result sets are merged in `RankingService.rerank()` using a dictionary keyed by `refid`, so one article is represented once. It requests up to `top_k` from each source but does not apply an output limit after union/ranking.

### Ranking algorithm

`app/services/ranking_service.py` uses:

```text
final = 0.40 × semantic_score
      + 0.20 × keyword_score
      + 0.35 × title_score
      + 0.05 × category_score
```

Scores are clamped to `[0, 1]`; candidates with final score below `0.25` are removed. Sort order is final, semantic, title, keyword descending.

Title score is exact = 1.00, title prefix = 0.85, query equal to one title word = 0.70, query contained within title = 0.50, otherwise 0. Category is exact = 1.00 or contains query = 0.60.

Qdrant `item.score` is semantic score. Keyword SQL does not calculate a `keyword_score`; the ranker uses fallback `1.0` for every keyword result. This makes keyword presence a fixed 0.20 contribution rather than a relevance measure. Category is not selected/populated during the main article indexing query, so meaningful category ranking is not established by current code.

## 12. Response builder

`ResponseBuilder.build()` returns `count` and item fields `refid`, `cn_id`, `title`, `category`, `deeplink`, `language`, `image`, and `score`.

There is a current key mismatch: the ranker creates `language` and `score`, while the builder reads `lang` and `final_score`. Therefore actual responses map language to `""` and score to `0.0`, even though ranking calculated a score. This is implemented behavior, not an intended feature.

## 13. Analytics, clicks, and suggestions

`AnalyticsService.start()` records `time.perf_counter()`; `finish()` calculates elapsed seconds and calls `AnalyticsRepository.log_search()` to insert query, normalized query, language, result count, and response time into `search_logs`. `SearchService` always passes language `"ta"`. Insert failure is logged and swallowed.

`/click` calls `AnalyticsRepository.log_click()` to insert `query`, `refid`, and `position` into `search_clicks`. There are no session/user/event identifiers, click-result verification, deduplication, or ranking feedback loop. A failed insert still produces the success response.

Suggestions are handled by `SuggestionService` and `SuggestionRepository`: after two-character minimum and whitespace normalization, SQL selects matching active `cn_title` values. Prefix matches rank before contains matches, then shorter titles first. The service removes duplicate strings preserving order. Popularity, transliteration, fuzzy matching, and caching are **Not currently implemented**.

## 14. Transliteration

The active search pipeline uses `TransliterationService`: a one-time JSON dictionary load and exact token substitution from Tanglish/English-like keys to Tamil values.

`Transliterator` is separate, unused by query search, and declares `ai4bharat/indictrans2-en-indic-1B`. It only implements `tanglish_to_tamil(text)` using tokenizer/model generation. Its claimed Tanglish input is not otherwise configured with language tokens or preprocessing in this repository.

`DocumentBuilder` attempts `Transliterator.tamil_to_tanglish(tamil_text)`, a method that does not exist and is called as a class method. Consequently it blocks both index workers. Bidirectional Tamil/Tanglish indexing is **Not currently implemented**.

## 15. Indexing, daily indexing, and background processing

### Full indexing

`python -m app.workers.full_index_worker` is the available direct module execution path. It reads all active articles, batches them in hard-coded groups of 256, parses XML, builds documents, embeds documents in batches of 32, then Qdrant-upserts by `refid`.

```text
MySQL → ArticleRepository.get_all_articles → XMLParser → DocumentBuilder
      → BGE-M3 → SearchRepository/VectorDB → Qdrant
```

`DocumentBuilder.MAX_CHARS` is 1,800. Config has `MAX_DOCUMENT_LENGTH=1800`, `DB_BATCH_SIZE=100`, and `EMBEDDING_BATCH_SIZE=16`, but workers/builder use independent hard-coded values. Full indexing does not call `create_collection`.

### Daily/incremental indexing

`DailyIndexWorker` requests the newest 100 active rows (`ORDER BY refid DESC LIMIT 100`) and upserts all of them. It does not use `IndexRepository`, last-indexed `refid`, timestamps, content hashes, or update versions. For example, while helper SQL could use last indexed `24400` then fetch `24401` and `24402`, no worker actually performs that flow. The current daily job repeats the latest window and may miss changes outside it.

The worker imports `app.services.email_service.EmailService`, but that file does not exist. Importing the daily worker therefore fails before indexing/scheduling. Scheduler logging (`scheduler_logs`) is intended but cannot be reached under that import failure.

### Background execution

`app/scheduler/scheduler.py` is a separate blocking process. It registers a cron job at hard-coded 00:10 and calls `DailyIndexWorker.run()`, then immediately calls `scheduler.start()`. It is not a FastAPI background task and does not run with the API unless independently launched. The config schedule constants are unused. Celery, systemd, container orchestration, queues, retry policies, and job locking are **Not currently implemented / Not found in the repository**.

## 16. Configuration and dependencies

`app/config.py` defines the following groups. Sensitive settings are redacted.

| Group | Variables | Notes |
| --- | --- | --- |
| MySQL | `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD=<SECRET>` | used by `database.py` |
| Embedding | `EMBEDDING_MODEL` | value duplicates model string but code hard-codes BGE-M3 instead of importing it |
| Qdrant | `QDRANT_HOST`, `QDRANT_PORT`, `COLLECTION_NAME`, `VECTOR_SIZE` | used by VectorDB |
| Search | `TOP_K_RESULTS`, `SIMILARITY_THRESHOLD` | declared, not used |
| Indexing | `DB_BATCH_SIZE`, `EMBEDDING_BATCH_SIZE`, `MAX_DOCUMENT_LENGTH` | declared, not used by workers/builder |
| Database pool | `DB_POOL_SIZE`, `DB_MAX_OVERFLOW`, `DB_POOL_RECYCLE` | declared but database engine hard-codes equivalents |
| Logging | `LOG_LEVEL` | declared, not used |
| Scheduling | `DAILY_INDEX_HOUR`, `DAILY_INDEX_MINUTE` | declared, scheduler hard-codes values |
| Email | `SMTP_HOST`, `SMTP_PORT`, `SMTP_EMAIL`, `SMTP_PASSWORD=<SECRET>`, `ADMIN_EMAIL` | email implementation missing |

An `app/.env` file exists, and `python-dotenv` is pinned, but no `load_dotenv()` or environment lookup exists. It is not an effective configuration source.

`requirements.txt` pins FastAPI/Uvicorn (HTTP), SQLAlchemy/PyMySQL (MySQL), qdrant-client (vector database), sentence-transformers/transformers/torch/numpy (embeddings and IndicTrans2), BeautifulSoup/lxml (XML parsing), APScheduler (cron), Pydantic (validation), and tqdm (index progress). Pandas, Requests, RapidFuzz, and python-dotenv are not imported by the reviewed application source. Python version is **Not found in the repository**.

## 17. Error handling, logging, and health

Qdrant methods, hybrid search, transliteration dictionary loading, and repository analytics methods wrap work in `try/except`, log exception traces, then mostly re-raise. Search therefore normally fails with FastAPI default 500 on Qdrant/model/MySQL retrieval errors.

Analytics and suggestion services catch errors and continue: analytics is best effort; suggestions return `[]`. The API has no custom HTTP error payloads, dependency timeouts/retries, error codes, or observability middleware.

`vector_db.py` calls global `logging.basicConfig(level=logging.INFO, format=...)`. Other modules use `logging.getLogger(__name__)`; embedding and workers use `print`. Important messages include BGE-M3 loading, Qdrant collection/upsert/search errors, hybrid result counts, suggestion counts, analytics completion, and scheduler status. Structured logs, request IDs, log redaction, log rotation, and centralized configuration are **Not currently implemented**.

`GET /health` returns a healthy constant with service/version/timestamp; it is application liveness only and does not verify external dependencies.

## 18. Performance, scalability, and concurrent users

No benchmark results are in the repository. The model is shared per Python process, avoiding repeated in-process loading, but first request loading may be slow and CPU inference is resource-intensive. Each request creates an embedding, performs Qdrant retrieval, runs a MySQL contains search, ranks an in-memory union, and synchronously writes analytics.

Likely bottlenecks are BGE-M3 CPU encoding, MySQL `LIKE '%query%'` scans as data grows, and synchronous persistence under traffic. Qdrant is the vector-search component designed to avoid application-level vector scans, but actual index/server tuning is external to this repository. The engine allows 10 pooled MySQL connections plus 20 overflow. No cache, queue, concurrency limit, timeout, or capacity test exists.

At 10,000/100,000/1,000,000 articles, Qdrant can remain the intended semantic retrieval layer, but actual capacity depends on the unconfigured Qdrant deployment and hardware. Full indexing currently loads all rows into memory before batching, which becomes progressively less suitable. At 100/500/1,000 concurrent users, support cannot be claimed without testing: CPU model work, Uvicorn process configuration, Qdrant, and MySQL pool become limiting. Multiple Uvicorn workers would load separate BGE-M3 copies, increasing memory use.

## 19. Deployment and security

Actual deployment artifacts—Dockerfile, Compose/Kubernetes manifests, reverse-proxy config, CI/CD, migrations, process-manager/service definitions, and HTTPS setup—are **Not found in the repository**.

For development, install `requirements.txt`, provision MySQL/Qdrant, ensure collection creation, index content after fixing the worker blocker, and run Uvicorn. A production topology such as `Client → Nginx/HTTPS → Uvicorn/FastAPI workers → MySQL and Qdrant` is a recommendation, not existing implementation. Gunicorn can supervise multiple Uvicorn workers in a Unix production setup; it is not a dependency here.

Security review:

| Area | Current state |
| --- | --- |
| Authentication/authorization | Not found. |
| Secrets | Hard-coded config and `.env` exist; environment loading is not implemented. Do not commit production secrets. |
| SQL injection | SQL uses SQLAlchemy bound parameters, which is positive. |
| Input validation | Search/click Pydantic validation exists; suggest has no explicit length limit. |
| Rate limiting/CORS/HTTPS | Not found. |
| Privacy | Raw search query and click data are stored; consent/retention/redaction are not found. |

## 20. Limitations, roadmap, and code quality

### Confirmed limitations

1. Indexing calls a nonexistent transliteration method; daily indexing also imports a missing email service.
2. ResponseBuilder uses mismatched ranker keys, yielding blank language and zero score.
3. Credentials/configuration are hard-coded; `.env` support is absent.
4. Keyword relevance is a constant fallback, and contains searches may be expensive.
5. `top_k` is not enforced after merging results.
6. Checkpoint-based incremental indexing exists only as unused repository helpers.
7. Health checking, authentication, rate limiting, CORS, caching, monitoring, tests, migrations, and deployment documentation are absent.
8. `SearchResult`, `LanguageService`, `RelatedRepository`, `IndexRepository`, `vocabulary.json`, and several dependencies/config values are unused.
9. README is empty.

### Production improvement roadmap

**Priority 1 — Required:** repair indexing and response key mismatches; implement secret-backed environment configuration; add migration/schema management; provision dependency-aware health/readiness checks; add authentication, HTTPS, CORS and rate limits; test failure behavior.

**Priority 2 — Recommended:** make the incremental worker use a durable checkpoint or update timestamp; apply final `top_k`; replace fixed keyword score with a meaningful score; add SQL indexes/full-text strategy; add structured logs, metrics, tracing, backups, timeouts, retries, and supervised worker deployment.

**Priority 3 — Future:** query spelling/fuzzy handling, vocabulary/synonym use, learned click-based ranking, multilingual retrieval evaluation, caching, GPU/worker capacity tuning, and related-content APIs.

### Code quality review

The code has a recognizable API/service/repository separation and uses bound SQL. Concerns are duplicated/hard-coded configuration, inconsistent logging, sparse type hints in repositories/workers, unused artifacts, no tests, missing implementation referenced by imports/calls, and mismatched field naming (`lang`/`language`, `score`/`final_score`).

## 21. Sequences, data flow, and examples

### Complete search sequence

```mermaid
sequenceDiagram
    participant U as User
    participant F as FastAPI
    participant Q as QueryProcessor
    participant E as EmbeddingService/BGE-M3
    participant V as Qdrant
    participant K as KeywordRepository
    participant M as MySQL
    participant R as RankingService
    participant A as Analytics
    participant B as ResponseBuilder
    U->>F: POST /search
    F->>Q: process(query)
    Q-->>F: normalized/transliterated query
    F->>E: encode(query)
    E->>V: query_points(vector)
    V-->>F: semantic candidates
    F->>K: search(query)
    K->>M: LIKE title/share_text
    M-->>F: keyword candidates
    F->>R: rerank and merge by refid
    R-->>F: filtered sorted dictionaries
    F->>A: log search (best effort)
    A->>M: INSERT search_logs
    F->>B: build response
    B-->>U: JSON response
```

### Complete indexing sequence

```mermaid
sequenceDiagram
    participant CW as Content writer
    participant M as MySQL/web_content_gen
    participant W as FullIndexWorker
    participant AR as ArticleRepository
    participant P as XMLParser
    participant D as DocumentBuilder
    participant E as BGE-M3
    participant Q as Qdrant
    CW->>M: Store article/XML
    W->>AR: get_all_articles()
    AR->>M: SELECT active rows
    M-->>W: rows
    W->>P: parse XML
    P-->>W: Article
    W->>D: build search text
    Note over D: Currently fails: tamil_to_tanglish is absent
    D-->>W: intended search text
    W->>E: encode batches
    E-->>W: 1024-d vectors
    W->>Q: upsert refid/payload/vector
```

### Data flow

| Data | Storage | Purpose |
| --- | --- | --- |
| Article content/XML | MySQL `web_content_gen.xml_content` | Source content for indexing |
| Article title/link/language | MySQL; copied to Qdrant payload | Search/result metadata |
| Embeddings | Qdrant `spiritual_articles` | Semantic similarity search |
| Search logs | MySQL `search_logs` | Query/latency/result analytics |
| Click logs | MySQL `search_clicks` | Click analytics |
| Scheduler logs | MySQL `scheduler_logs` | Intended daily-job audit |
| Index checkpoint | MySQL `indexing_status` | Unused incremental-index support |

### Example search: `game`

1. `POST /search` validates `game`.
2. It remains `game` unless the dictionary contains an exact mapping.
3. BGE-M3 produces a normalized query vector.
4. Qdrant returns up to `top_k` similar points.
5. MySQL searches active title/share text using `%game%`.
6. Candidates merge on `refid`; duplicates are avoided.
7. Ranker computes weighted score and removes values below 0.25.
8. Search analytics attempts to log the original/processed query and elapsed time.
9. ResponseBuilder returns the result envelope; due to the known key mismatch, its emitted score is currently 0.0 and language empty.

### Example indexing: refid 24400 → 24401

The repository has `get_after_refid(24400)` that could fetch 24401 onward. The actual workers do not use it. Full indexing rereads every active article. Daily indexing rereads the latest 100 by descending `refid`, so it may include 24401 but has no stored proof that 24400 was last indexed.

## 22. Troubleshooting, setup, and API testing

### Troubleshooting

| Symptom | Likely cause | Relevant action |
| --- | --- | --- |
| Qdrant connection error | No Qdrant server at configured host/port or collection missing. | Start/provision Qdrant; create `spiritual_articles` with size 1024/cosine. |
| Qdrant compatibility/version issue | `check_compatibility=False` suppresses client compatibility checking. | Align Qdrant server/client versions and inspect server logs. |
| BGE-M3 load failure | Missing dependency, model download/cache issue, insufficient resources. | Install requirements and ensure model access/resources. |
| MySQL connection error | Server/schema/credentials unavailable. | Provision referenced database/tables and configure securely. |
| Empty results | No indexed Qdrant data, no keyword matches, or results under 0.25. | Verify collection count, article status, indexing, and query behavior. |
| Response scores all zero | ResponseBuilder reads `final_score` rather than ranker `score`. | Repair the code mismatch before relying on scores. |
| Index worker fails | Missing `tamil_to_tanglish` method. | Implement/fix the referenced transformation. |
| Daily worker/scheduler fails immediately | Missing `app.services.email_service`. | Add that service or remove/replace its dependency. |
| Vector dimension error | Model vector length differs from collection size. | Use matching 1024-dimensional BGE-M3 vectors/collection. |
| Port/startup conflict | Another process uses 8000, 3306, or 6333. | Stop/reconfigure conflicting service and match config. |

### Developer setup

1. Clone/open the repository.
2. Create and activate a Python virtual environment.
3. Install `pip install -r requirements.txt`.
4. Configure MySQL/Qdrant settings securely. Current code requires changing config or implementing environment loading; `.env` alone is ineffective.
5. Start MySQL and create the required schema/tables. DDL is **Not found in the repository**.
6. Start Qdrant on configured host/port.
7. Create the collection using `SearchRepository.create_collection()` or equivalent code. No command-line bootstrap script is provided.
8. Fix the documented indexing blocker before running `python -m app.workers.full_index_worker`.
9. Start `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
10. Open `http://localhost:8000/docs` for Swagger UI and test the endpoints above.

### API testing

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/search -H "Content-Type: application/json" -d '{"query":"game","top_k":20}'
curl -X POST http://localhost:8000/click -H "Content-Type: application/json" -d '{"query":"game","refid":123,"position":1}'
curl "http://localhost:8000/suggest?query=ga"
```

## 23. Executive summary

This project is intended to make spiritual articles easier to find than a literal keyword search alone: BGE-M3 represents the meaning of a query as a 1,024-number vector, and Qdrant efficiently finds nearby article vectors. MySQL remains the authoritative article store and provides keyword search, suggestions, and analytics. Hybrid search combines both sources so exact words and semantic similarity can contribute.

The 1,024 dimensions are the representation size expected by BGE-M3 and the Qdrant collection must use the same size. Qdrant exists to search these high-dimensional vectors efficiently, while MySQL is appropriate for structured content and operational logs. New-content indexing is intended through workers, but reliable incremental indexing is not wired in: the full worker rereads all active content and the daily worker rereads only the newest 100.

Before production, the project needs the indexing and response defects fixed, secure real environment configuration, schema/deployment assets, dependency-aware health checks, authentication/rate limiting, reliable scheduler operation, tests, monitoring, and performance/capacity validation.
