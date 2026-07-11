from app.services.query_processor import QueryProcessor
from app.services.hybrid_search import HybridSearch
from app.services.ranking_service import RankingService
from app.services.response_builder import ResponseBuilder


class SearchService:

    def __init__(self):

        self.processor = QueryProcessor()

        self.hybrid = HybridSearch()

        self.ranker = RankingService()

    def search(
        self,
        query: str,
        top_k: int = 20
    ):

        # -----------------------------------
        # Process Query
        # -----------------------------------
        processed_query = self.processor.process(query)

        # -----------------------------------
        # Hybrid Search
        # -----------------------------------
        semantic_results, keyword_results = self.hybrid.search(
            processed_query,
            top_k
        )

        # -----------------------------------
        # Re-rank Results
        # -----------------------------------
        ranked_results = self.ranker.rerank(
            processed_query,
            semantic_results,
            keyword_results
        )

        # -----------------------------------
        # Build Response
        # -----------------------------------
        return ResponseBuilder.build(
            ranked_results
        )