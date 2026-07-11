from app.services.vector_db import VectorDB


class SearchRepository:

    def __init__(self):

        self.vector_db = VectorDB()

    def search(
        self,
        embedding,
        limit=20
    ):

        return self.vector_db.search(
            embedding=embedding,
            limit=limit
        )

    def count(self):

        return self.vector_db.count()

    def create_collection(self):

        self.vector_db.create_collection()

    def delete_collection(self):

        self.vector_db.delete_collection()

    def upsert(
        self,
        articles,
        embeddings
    ):

        self.vector_db.upsert_batch(
            articles,
            embeddings
        )