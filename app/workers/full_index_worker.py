from app.repositories.article_repository import ArticleRepository
from app.repositories.search_repository import SearchRepository

from app.services.embedding import EmbeddingService
from app.services.parser import XMLParser
from app.services.document_builder import DocumentBuilder


class FullIndexWorker:

    def __init__(self):

        self.embedder = EmbeddingService()
        self.repository = SearchRepository()

    def run(self):

        print("=" * 60)
        print("FULL INDEX STARTED")
        print("=" * 60)

        rows = ArticleRepository.get_all_articles()

        if not rows:

            print("No Articles Found")
            return

        batch_size = 256

        total = len(rows)

        print(f"Total Articles : {total}")

        for start in range(0, total, batch_size):

            end = min(start + batch_size, total)

            batch = rows[start:end]

            articles = []

            documents = []

            for row in batch:

                article = XMLParser.parse(
                    row.refid,
                    row.cn_id,
                    row.cn_title,
                    row.deeplink,
                    row.lang,
                    row.xml_content
                )

                article = DocumentBuilder.build(article)

                articles.append(article)

                documents.append(article.search_text)

            embeddings = self.embedder.get_model().encode(

                documents,

                batch_size=32,

                normalize_embeddings=True,

                convert_to_numpy=True,

                show_progress_bar=True

            )

            self.repository.upsert(
                articles,
                embeddings
            )

            print(f"Indexed {end}/{total}")

        print("=" * 60)
        print("FULL INDEX COMPLETED")
        print("=" * 60)


if __name__ == "__main__":

    FullIndexWorker().run()