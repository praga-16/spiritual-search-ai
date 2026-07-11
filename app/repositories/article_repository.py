from sqlalchemy import text
from app.database import engine


class ArticleRepository:

    # ==========================================
    # Total Active Articles
    # ==========================================
    @staticmethod
    def count():

        query = text("""
            SELECT COUNT(*) AS total
            FROM web_content_gen
            WHERE stat='A'
        """)

        with engine.connect() as conn:
            return conn.execute(query).scalar()

    # ==========================================
    # Batch Indexing (Initial Index)
    # ==========================================
    @staticmethod
    def get_batch(offset=0, limit=100):

        query = text("""
            SELECT
                refid,
                cn_id,
                cn_title,
                xml_content,
                deeplink,
                lang
            FROM web_content_gen
            WHERE stat='A'
            ORDER BY refid
            LIMIT :limit OFFSET :offset
        """)

        with engine.connect() as conn:

            return conn.execute(

                query,

                {
                    "offset": offset,
                    "limit": limit
                }

            ).fetchall()

    # ==========================================
    # Resume Indexing
    # ==========================================
    @staticmethod
    def get_after_refid(last_refid, limit=100):

        query = text("""
            SELECT
                refid,
                cn_id,
                cn_title,
                xml_content,
                deeplink,
                lang
            FROM web_content_gen
            WHERE stat='A'
              AND refid > :last_refid
            ORDER BY refid
            LIMIT :limit
        """)

        with engine.connect() as conn:

            return conn.execute(

                query,

                {
                    "last_refid": last_refid,
                    "limit": limit
                }

            ).fetchall()

    # ==========================================
    # Daily Index
    # ==========================================
    @staticmethod
    def get_new_articles(limit=100):

        query = text("""
            SELECT
                refid,
                cn_id,
                cn_title,
                xml_content,
                deeplink,
                lang
            FROM web_content_gen
            WHERE stat='A'
            ORDER BY refid DESC
            LIMIT :limit
        """)

        with engine.connect() as conn:

            return conn.execute(

                query,

                {
                    "limit": limit
                }

            ).fetchall()

    # ==========================================
    # Single Article
    # ==========================================
    @staticmethod
    def get_by_refid(refid):

        query = text("""
            SELECT
                refid,
                cn_id,
                cn_title,
                xml_content,
                deeplink,
                lang
            FROM web_content_gen
            WHERE refid=:refid
        """)

        with engine.connect() as conn:

            return conn.execute(

                query,

                {
                    "refid": refid
                }

            ).fetchone()
        

# ==========================================
# Get All Articles
# ==========================================
    @staticmethod
    def get_all_articles():

        query = text("""
            SELECT
                refid,
                cn_id,
                cn_title,
                xml_content,
                deeplink,
                lang
            FROM web_content_gen
            WHERE stat='A'
            ORDER BY refid
        """)

        with engine.connect() as conn:

            return conn.execute(query).fetchall()