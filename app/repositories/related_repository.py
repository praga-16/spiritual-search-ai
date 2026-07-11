from app.services.vector_db import VectorDB


class RelatedRepository:

    def __init__(self):

        self.vector = VectorDB()

    def get_by_refid(self, refid):

        return self.vector.get_point(refid)

    def search(self, vector, limit=6):

        return self.vector.search(
            vector,
            limit=limit
        )