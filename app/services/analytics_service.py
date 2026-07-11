import time

from app.repositories.analytics_repository import AnalyticsRepository


class AnalyticsService:

    @staticmethod
    def start():

        return time.time()

    @staticmethod
    def finish(

        start_time,

        query,

        normalized_query,

        language,

        result_count

    ):

        elapsed = time.time() - start_time

        AnalyticsRepository.log_search(

            query,

            normalized_query,

            language,

            result_count,

            elapsed

        )