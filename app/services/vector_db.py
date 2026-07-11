from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
)

from app.config import (
    QDRANT_HOST,
    QDRANT_PORT,
    COLLECTION_NAME,
    VECTOR_SIZE,
)


class VectorDB:

    def __init__(self):

        self.client = QdrantClient(
            host=QDRANT_HOST,
            port=QDRANT_PORT
        )

    # -----------------------------
    # Create Collection
    # -----------------------------
    def create_collection(self):

        collections = self.client.get_collections().collections

        names = [c.name for c in collections]

        if COLLECTION_NAME not in names:

            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=VECTOR_SIZE,
                    distance=Distance.COSINE
                )
            )

            print("✅ Collection Created")

        else:

            print("✅ Collection Already Exists")

    # -----------------------------
    # Insert Batch
    # -----------------------------
    def upsert_batch(self, articles, embeddings):

        points = []

        for article, embedding in zip(articles, embeddings):

            points.append(

                PointStruct(

                    id=article.refid,

                    vector=embedding.tolist(),

                    payload={

                        "refid": article.refid,

                        "cn_id": article.cn_id,

                        "title": article.title,

                        "deeplink": article.deeplink,

                        "lang": article.lang,

                        "category": getattr(article, "category", ""),

                        "image": getattr(article, "image", "")

                    }

                )

            )

        self.client.upsert(

            collection_name=COLLECTION_NAME,

            wait=True,

            points=points

        )

    # -----------------------------
    # Search
    # -----------------------------
    def search(
        self,
        embedding,
        limit=20
    ):

        results = self.client.search(

            collection_name=COLLECTION_NAME,

            query_vector=embedding.tolist(),

            limit=limit,

            with_payload=True

        )

        return results

    # -----------------------------
    # Collection Count
    # -----------------------------
    def count(self):

        return self.client.count(
            collection_name=COLLECTION_NAME
        ).count

    # -----------------------------
    # Delete Collection
    # -----------------------------
    def delete_collection(self):

        self.client.delete_collection(
            collection_name=COLLECTION_NAME
        )

    # -----------------------------
    # Get Point by RefID
    # -----------------------------
    def get_point(self, refid):

        result = self.client.retrieve(

            collection_name=COLLECTION_NAME,

            ids=[refid],

            with_vectors=True,

            with_payload=True

        )

        if len(result) == 0:
            return None

        return result[0]