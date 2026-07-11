from sqlalchemy import text
from app.database import engine


class AnalyticsRepository:

    @staticmethod
    def log_search(
        query,
        normalized_query,
        language,
        result_count,
        response_time
    ):

        sql = text("""

        INSERT INTO search_logs(

            query,
            normalized_query,
            language,
            result_count,
            response_time

        )

        VALUES(

            :query,
            :normalized_query,
            :language,
            :result_count,
            :response_time

        )

        """)

        with engine.begin() as conn:

            conn.execute(sql, {

                "query": query,

                "normalized_query": normalized_query,

                "language": language,

                "result_count": result_count,

                "response_time": response_time

            })

    @staticmethod
    def log_click(

        query,

        refid,

        position

    ):

        sql = text("""

        INSERT INTO search_clicks(

            query,

            refid,

            position

        )

        VALUES(

            :query,

            :refid,

            :position

        )

        """)

        with engine.begin() as conn:

            conn.execute(sql, {

                "query": query,

                "refid": refid,

                "position": position

            })  