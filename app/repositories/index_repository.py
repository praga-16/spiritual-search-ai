from sqlalchemy import text

from app.database import engine


class IndexRepository:

    @staticmethod
    def get_last_refid(process_name):

        query = text("""

            SELECT last_refid

            FROM indexing_status

            WHERE process_name=:name

        """)

        with engine.connect() as conn:

            row = conn.execute(

                query,

                {

                    "name": process_name

                }

            ).fetchone()

            if row:

                return row.last_refid

            return 0

    @staticmethod
    def save_last_refid(

        process_name,

        refid

    ):

        query = text("""

            UPDATE indexing_status

            SET last_refid=:refid

            WHERE process_name=:name

        """)

        with engine.begin() as conn:

            conn.execute(

                query,

                {

                    "name": process_name,

                    "refid": refid

                }

            )