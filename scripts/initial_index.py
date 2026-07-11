import time
from app.repositories.index_repository import IndexRepository
from app.repositories.article_repository import ArticleRepository
from app.services.parser import XMLParser
from app.services.document_builder import DocumentBuilder
from app.services.embedding import EmbeddingService
from app.services.vector_db import VectorDB

from app.config import (
    DB_BATCH_SIZE,
    EMBEDDING_BATCH_SIZE,
    MAX_DOCUMENT_LENGTH
)

# -------------------------------------------------
# Initialize Services
# -------------------------------------------------

vector_db = VectorDB()
vector_db.create_collection()

embedder = EmbeddingService()

total = ArticleRepository.count()

print("=" * 60)
print(f"Total Articles : {total}")
print("=" * 60)

last_refid = IndexRepository.get_last_refid(
    "initial_index"
)

processed = last_refid

start_time = time.time()

while True:

    # -----------------------------
    # Read Batch
    # -----------------------------
    rows = ArticleRepository.get_after_refid(
        last_refid,
        DB_BATCH_SIZE
    )

    if not rows:
        break

    articles = []
    documents = []

    # -----------------------------
    # Parse XML
    # -----------------------------
    parse_start = time.time()

    for row in rows:

        article = XMLParser.parse(
            row.refid,
            row.cn_id,
            row.cn_title,
            row.deeplink,
            row.lang,
            row.xml_content
        )

        article = DocumentBuilder.build(article)

        # Reduce document size
        article.search_text = article.search_text[
            :MAX_DOCUMENT_LENGTH
        ]

        articles.append(article)
        documents.append(article.search_text)

    parse_time = time.time() - parse_start

    # -----------------------------
    # Generate Embeddings
    # -----------------------------
    embedding_start = time.time()

    embeddings = embedder.get_model().encode(
        documents,
        batch_size=EMBEDDING_BATCH_SIZE,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    embedding_time = time.time() - embedding_start

    # -----------------------------
    # Upload to Qdrant
    # -----------------------------
    upload_start = time.time()

    vector_db.upsert_batch(
        articles,
        embeddings
    )

    last_refid = articles[-1].refid

    IndexRepository.save_last_refid(
        "initial_index",
        last_refid
    )

    upload_time = time.time() - upload_start

    processed += len(rows)
    

    elapsed = time.time() - start_time

    percent = (processed / total) * 100

    avg_time = elapsed / processed

    eta = avg_time * (total - processed)

    print(
        f"[{percent:.2f}%] "
        f"{processed}/{total} | "
        f"Parse:{parse_time:.2f}s | "
        f"Embed:{embedding_time:.2f}s | "
        f"Upload:{upload_time:.2f}s | "
        f"ETA:{eta/60:.1f} min"
    )

print("=" * 60)

print(f"Finished in {(time.time()-start_time)/60:.2f} Minutes")

print("=" * 60)