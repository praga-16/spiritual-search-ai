# Marriage Astro API — Technical Documentation

## Evidence basis and labels

This document is based only on the available repository files: Python source, JSON datasets, requirements.txt, env.example, index.html, and # test_marriage_api.py.

- **Confirmed from source code**: directly implemented or declared.
- **Existing documentation**: No README or other existing project documentation was found.
- **Inference**: a conclusion from confirmed code, explicitly identified.
- **Missing information**: identified as “Not found in source code” or “Cannot be determined from the available project files.”

The API-key value present in env.example is represented as [REDACTED].

## 1. Project overview

**Confirmed from source code:** Marriage Astro API is a FastAPI service for marriage compatibility (porutham) questions. It extracts two nakshatra/star names from free text, attempts rasi/pada mapping, reads compatibility facts from local JSON files, and returns a Tamil-language answer. It attempts to formulate the answer through Google Gemini; if Gemini fails or returns no text, it builds a factual fallback answer locally.

The repository also contains index.html, a standalone browser demonstration that calls the local API at http://127.0.0.1:8000.

**Missing information:** product owner, target users, calculation-data provenance, service-level objectives, and support process cannot be determined from the available project files.

### Project terminology

- nakshatra / star: records from starname.json.
- rasi and pada: position data from rasi_nakshatra_pada.json.
- mCount: total compatibility value from matchlist.json.
- m_1 through m_10: individual compatibility values from marriagematch.json. The code treats 1 as matched and 0 as not matched.

## 2. Architecture

### Overall system architecture

~~~mermaid
flowchart LR
    Browser[Standalone index.html demo] -->|POST /chat| API[FastAPI app.py]
    Client[Other HTTP client] -->|GET /health or POST /chat| API
    API --> Service[MarriageService]
    Service --> Data[(Local JSON data)]
    Service -->|when available| Gemini[Google GenAI / Gemini]
    Service -->|Gemini fails/no text| Fallback[Local factual fallback]
~~~

| Component | Confirmed responsibility | Relationships |
|---|---|---|
| app.py | Defines FastAPI app, CORS, schemas, and HTTP routes. | Delegates chat requests to the marriage service. |
| modules/marriage_module.py | Text parsing, lookup, Gemini prompt/call, fallback answer, and in-memory history. | Uses the JSON loader and ai.py helpers. |
| modules/__init__.py | Locates and loads UTF-8 JSON; defines DataFileError. | Used by MarriageService during initialization. |
| ai.py | Reads Gemini configuration and creates a cached Gemini client. | Used only while generating the Gemini answer. |
| data/*.json | Read-only reference and compatibility data. | Loaded into memory by MarriageService. |
| index.html | Client-side chat demonstration. | Uses browser Fetch to call /chat; it is not served by app.py. |

**Confirmed from source code:** MarriageService is a module-level singleton. During import, it loads all four datasets and builds indexes. The Gemini client is lazy-created and cached with lru_cache.

### Request lifecycle

~~~mermaid
sequenceDiagram
    participant C as Client
    participant F as FastAPI/CORS
    participant S as MarriageService
    participant D as In-memory JSON indexes
    participant G as Gemini (optional)
    C->>F: POST /chat {text}
    F->>F: Validate text length
    F->>S: get_marriage_answer_for_text(text)
    S->>S: Extract first two recognized stars
    alt Fewer than two stars
        S-->>F: ok=false response data
    else Context built
        S->>D: Resolve star, position, count, and detail data
        S->>G: generate_content(prompt)
        alt Gemini fails or response text is absent
            S->>S: Build factual fallback
        end
        S->>S: Store conversation history
        S-->>F: ok=true response data
    end
    F-->>C: JSON response
~~~

### Authentication and authorization

~~~mermaid
flowchart LR
    Request --> Route --> Response
~~~

**Confirmed from source code:** no authentication, token parsing, user model, role check, authorization policy, or authorization middleware exists. Both routes are publicly callable. CORS allows all origins, methods, and headers, and enables credentials.

### External service flow

~~~mermaid
sequenceDiagram
    participant S as MarriageService
    participant A as ai.py
    participant G as google.genai.Client
    S->>A: get_client() and get_model_name()
    A->>A: Read GEMINI_API_KEY and GEMINI_MODEL
    A->>G: Construct cached client
    S->>G: models.generate_content(model, prompt)
    G-->>S: response.text
    S-->>S: Use fallback on exception or no text
~~~

The Gemini prompt includes serialized MarriageContext and stored history. It instructs Gemini to answer in Tamil and only give factual compatibility information. These are prompt instructions; source code does not validate Gemini output afterward.

## 3. Project structure

~~~text
marriage prod/
├── app.py                         FastAPI application and routes
├── ai.py                          Gemini configuration/client helpers
├── index.html                     Standalone local browser demo
├── requirements.txt               Pinned dependencies
├── env.example                    Gemini configuration example; secret redacted
├── # test_marriage_api.py         Test module with nonstandard filename
├── data/
│   ├── starname.json              27 star records
│   ├── matchlist.json             913 match-count records
│   ├── marriagematch.json         1,296 detailed records
│   └── rasi_nakshatra_pada.json   36 position records
├── modules/
│   ├── __init__.py                JSON loader and DataFileError
│   └── marriage_module.py         MarriageService implementation
├── __pycache__/                   Generated Python cache
└── .pytest_cache/                 Generated pytest cache
~~~

No README, Dockerfile, Compose file, CI/CD workflow, database migration, seed script, infrastructure-as-code, or deployment manifest was found.

## 4. Technology stack

| Technology | Confirmed usage |
|---|---|
| Python | Application, service, loader, and test language. |
| FastAPI 0.116.1 | HTTP app, routes, OpenAPI, HTTPException, and middleware. |
| Pydantic 2.11.7 | ChatRequest and ChatResponse validation/schema models. |
| Uvicorn 0.35.0 | Declared ASGI-server dependency; no run command is defined. |
| Google GenAI 1.28.0 | Gemini client and generate_content call. |
| JSON local files | Read-only reference/compatibility storage. |
| Browser HTML/CSS/JavaScript Fetch | Local chat demo. |
| pytest and FastAPI TestClient | Test functions and HTTP client in the test file. pytest is not pinned in requirements.txt. |
| python-dotenv, openpyxl, pandas | Declared dependencies but not imported by application source. |

No database, ORM, distributed cache, message queue, cloud SDK, container tool, or build pipeline is found in source code.

## 5. Backend design

### Entry point and initialization

The ASGI application is app in app.py, declared with title Marriage Astro API and version 1.0.0. Its lifespan function only yields and performs no explicit startup/shutdown work. Importing app.py imports marriage_module.py, which creates the singleton service and loads all JSON data.

Only CORSMiddleware is registered:

~~~python
allow_origins=["*"]
allow_credentials=True
allow_methods=["*"]
allow_headers=["*"]
~~~

**Inference:** the declared Uvicorn package can serve app:app. Exact server command, worker count, binding, and production process manager cannot be determined from the available project files.

### Parsing and data lookup workflow

1. _extract_star_ids searches indexed English names case-insensitively, then Tamil names case-sensitively.
2. It de-duplicates matches and assigns the first match as female and second as male.
3. _extract_rasi_mentions searches configured rasi aliases; _extract_padas recognizes three regular-expression forms.
4. _find_position_id_for_star selects candidate position records and optionally filters by rasi and pada.
5. _build_context queries matchlist and marriagematch by position ID pair first, then input-star ID pair.
6. get_answer uses Gemini when it can; otherwise it returns a local factual fallback. It appends user/assistant entries to process-local history.

### Data architecture

~~~mermaid
erDiagram
    STARNAME {
        integer id "1..27"
        string tamil
        string english
    }
    POSITION {
        integer id "1..36"
        string rasi_tamil
        string rasi_english
        string nakshatra_tamil
        string nakshatra_english
        string pada
    }
    MATCHLIST {
        integer id
        integer fStarId "1..36"
        integer mStarId "1..36"
        integer mCount
    }
    MARRIAGEMATCH {
        integer id
        integer f_star "1..36"
        integer m_star "1..36"
        integer m_1
        integer m_2
        integer m_3
        integer m_4
        integer m_5
        integer m_6
        integer m_7
        integer m_8
        integer m_9
        integer m_10
    }
    STARNAME ||--o{ POSITION : "name lookup"
    POSITION ||--o{ MATCHLIST : "runtime pair lookup"
    POSITION ||--o{ MARRIAGEMATCH : "runtime pair lookup"
~~~

This diagram shows application lookup relationships, not database foreign-key constraints. Dataset record counts are: starname 27, rasi_nakshatra_pada 36, matchlist 913, and marriagematch 1,296. Pair keys are formatted as female-male strings.

### Error handling, logging, and jobs

| Condition | Confirmed behavior |
|---|---|
| Missing, too-short, or too-long text | FastAPI/Pydantic returns HTTP 422 before route execution. |
| Fewer than two recognized star names | HTTP 200 with ok=false, null IDs, and used_rasi_pada=false. |
| Missing or invalid JSON data | DataFileError during import/service initialization. |
| Missing Gemini key or Gemini failure | Local factual fallback after valid context building. |
| Exception escaping the route service call | HTTP 500 with detail containing the exception text. |

No project-owned logging configuration, retry policy, timeout, trace ID, error-reporting integration, background worker, scheduler, or queue is found. The chat route is synchronous; Gemini is called in the request path.

## 6. API documentation

FastAPI generates OpenAPI 3.1.0, title Marriage Astro API, version 1.0.0. Exactly two paths are declared.

## GET /health

### Purpose

Returns a fixed service-health payload.

### Authentication and authorization

None implemented.

### Request

No headers, path parameters, query parameters, or body are required.

### Business logic, database, and external services

Returns a literal dictionary. It does not query the JSON data or Gemini.

### Success response — 200

~~~json
{
  "ok": true,
  "service": "marriage-only"
}
~~~

### Example request

~~~http
GET /health HTTP/1.1
Host: 127.0.0.1:8000
~~~

No endpoint-specific error response is implemented.

## POST /chat

### Purpose

Accepts free text containing two recognized star names and returns compatibility information and lookup metadata.

### Authentication and authorization

None implemented.

### Headers

Content-Type: application/json should be used. No application-specific headers are read.

### Path/query parameters

None.

### Request body

~~~json
{
  "text": "Poosam female and Rohini male marriage"
}
~~~

| Field | Type | Required | Validation |
|---|---|---|---|
| text | string | Yes | Minimum length 2; maximum length 1,000. |

The public ChatRequest schema contains only text. Extra input fields are not used by the route.

### Business logic

The first two recognized names become the female and male inputs. The service looks up position, match-count, and detail data; calls Gemini; and uses the local fallback when Gemini fails. There are no database writes.

### External services

Google Gemini through google.genai.Client.models.generate_content, after a valid context is built.

### Success response — 200

~~~json
{
  "ok": true,
  "answer": "Tamil-language answer generated by Gemini or local fallback",
  "female_star_id": 4,
  "male_star_id": 8,
  "female_lookup_id": 5,
  "male_lookup_id": 11,
  "used_rasi_pada": true
}
~~~

| Field | Type | Meaning |
|---|---|---|
| ok | boolean | True after two-star context is built; false otherwise. |
| answer | string | Gemini answer, local fallback, or request for two stars. |
| female_star_id, male_star_id | integer/null | First and second extracted 1–27 star IDs. |
| female_lookup_id, male_lookup_id | integer/null | Resolved 1–36 position IDs or input-star IDs; null without context. |
| used_rasi_pada | boolean/null | True when either position record is found. Position lookup is attempted even if rasi/pada were absent. |

When the service cannot find two stars, it returns HTTP 200 with ok=false, null IDs, and used_rasi_pada=false.

### Validation error — 422

~~~json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["body", "text"],
      "msg": "String should have at least 2 characters",
      "input": "x",
      "ctx": { "min_length": 2 }
    }
  ]
}
~~~

The exact validation payload varies with invalid input.

### Internal error — 500

~~~json
{
  "detail": "Internal server error: [implementation exception text]"
}
~~~

### Example request

~~~http
POST /chat HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/json

{"text":"Poosam female and Rohini male marriage"}
~~~

## 7. Configuration, security, and deployment

| Variable | Confirmed behavior |
|---|---|
| GEMINI_API_KEY | Required to construct Gemini client. The example value is [REDACTED]. |
| GEMINI_MODEL | Optional selected model; defaults to gemini-1.5-pro. |

python-dotenv is not called from application source. Thus, a dotenv file alone is not loaded unless another process supplies that behavior.

Confirmed security findings: no auth/authz exists; CORS permits all origins/methods/headers; route HTTP 500 responses can include implementation exception text; and env.example has a sensitive API-key value.

**Missing information:** Docker/container configuration, deployment manifests, TLS/reverse proxy, secret manager, monitoring, alerting, backups, CI/CD, rollback, host/port binding, and scaling strategy are not found in source code.

conversation_store is a process-global in-memory dictionary. It is not persistent, bounded by session count, or shared across processes; restarting the process loses it.

## 8. Frontend demo

index.html is not mounted as a FastAPI static asset. It contains inline HTML/CSS/JavaScript, hard-codes API_BASE to the local API, sends only text, displays answer, and renders ok/used_rasi_pada metadata. It does not authenticate or send a session identifier.

## 9. Tests and verified findings

The test module defines seven tests: health, star-only cases, rasi/star/pada cases, ambiguous inputs, invalid inputs, advice-word checks, and intended multi-turn behavior.

- Running python -m pytest -q found no tests because # test_marriage_api.py does not match pytest’s normal test_*.py discovery pattern.
- Explicit execution using python -m pytest '.\# test_marriage_api.py' -q yielded **6 passed, 1 failed**.
- The failed test was test_rasi_star_pada_cases: at least one case returned ok=false where the test expects true.

## 10. Verified inconsistencies and missing information

| Item | Confirmed evidence |
|---|---|
| Custom session IDs are not in the API contract. | Tests send session_id, but ChatRequest only defines text and chat() does not pass a session ID. Requests use the service default session ID, default. |
| Test file is not default-discoverable. | Its filename begins # rather than test_. |
| Rasi/pada test group currently fails. | Explicit pytest run gave 6 passed, 1 failed. |
| Role assignment follows name-match order. | The service does not parse female/male/girl/boy words; first star is female, second is male. |
| Rasi results do not follow input text order. | Rasi extraction iterates RASI_ALIASES dictionary order. |
| Position lookup occurs without supplied rasi/pada. | _build_context calls position lookup for every recognized star. |
| Demo is not served by the API. | app.py has only /health and /chat; no static mount. |

No existing project documentation was found for comparison. Database migrations, seeds, workers, queue configuration, API rate limiting, formal versioning policy, and OpenAPI publication/deployment process are not found in source code.
