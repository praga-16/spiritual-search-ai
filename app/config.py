# ==========================================================
# DATABASE CONFIGURATION
# ==========================================================

DB_HOST = "localhost"
DB_PORT = 3306
DB_NAME = "spiritual_db"
DB_USER = "root"
DB_PASSWORD = ""

# ==========================================================
# EMBEDDING MODEL
# ==========================================================

# Production Model
EMBEDDING_MODEL = "BAAI/bge-m3"
# ==========================================================
# QDRANT
# ==========================================================

QDRANT_HOST = "localhost"
QDRANT_PORT = 6333

COLLECTION_NAME = "spiritual_articles"

# BGE-M3 embedding dimension
VECTOR_SIZE = 1024

# ==========================================================
# INDEXING CONFIGURATION
# ==========================================================

# Number of articles fetched from MySQL in one batch
DB_BATCH_SIZE = 100

# Number of documents sent to the embedding model at once
EMBEDDING_BATCH_SIZE = 16

# Maximum characters sent to the embedding model
# (Improves indexing speed significantly)
MAX_DOCUMENT_LENGTH = 1800

# ==========================================================
# SEARCH CONFIGURATION
# ==========================================================

TOP_K_RESULTS = 20

SIMILARITY_THRESHOLD = 0.50

# ==========================================================
# LOGGING
# ==========================================================

LOG_LEVEL = "INFO"

# ==========================================================
# DAILY INDEXER
# ==========================================================

DAILY_INDEX_HOUR = 0

DAILY_INDEX_MINUTE = 10