from sqlalchemy import text
from app.database import engine


class SuggestionRepository:

    @staticmethod
    def suggest(query, limit=10):

        sql = text("""

        SELECT
            cn_title,

            CASE
                WHEN LOWER(cn_title) LIKE :prefix THEN 1
                WHEN LOWER(cn_title) LIKE :contains THEN 2
                ELSE 3
            END AS rank_order

        FROM web_content_gen

        WHERE
            stat='A'
            AND cn_title IS NOT NULL
            AND cn_title <> ''
            AND LOWER(cn_title) LIKE :contains

        ORDER BY
            rank_order,
            LENGTH(cn_title)

        LIMIT :limit

        """)

        with engine.connect() as conn:

            rows = conn.execute(

                sql,

                {
                    "prefix": f"{query.lower()}%",
                    "contains": f"%{query.lower()}%",
                    "limit": limit
                }

            ).fetchall()

        return [row.cn_title for row in rows]