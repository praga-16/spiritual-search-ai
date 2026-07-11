from sqlalchemy import text

from app.database import engine


class KeywordRepository:

    @staticmethod
    def search(query, limit=20):

        sql = text("""

        SELECT

            refid,
            cn_id,
            cn_title,
            deeplink,
            lang

        FROM web_content_gen

        WHERE

            stat='A'

            AND (

                CONVERT(cn_title USING utf8mb4) LIKE :query

                OR

                CONVERT(share_text USING utf8mb4) LIKE :query

            )

        ORDER BY refid DESC

        LIMIT :limit

        """)

        with engine.connect() as conn:

            return conn.execute(

                sql,

                {

                    "query": f"%{query}%",

                    "limit": limit

                }

            ).fetchall()