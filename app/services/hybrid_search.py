from app.services.embedding import EmbeddingService
from app.repositories.search_repository import SearchRepository
from app.repositories.keyword_repository import KeywordRepository


class HybridSearch:

    def __init__(self):

        self.embedder = EmbeddingService()

        self.semantic_repo = SearchRepository()

        self.keyword_repo = KeywordRepository()

    def search(self, query, top_k=20):

        embedding = self.embedder.get_model().encode(

            query,

            normalize_embeddings=True,

            convert_to_numpy=True

        )

        semantic = self.semantic_repo.search(

            embedding,

            limit=top_k

        )

        keyword = self.keyword_repo.search(

            query,

            limit=top_k

        )

        return semantic, keyword