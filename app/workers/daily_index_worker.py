from app.repositories.article_repository import ArticleRepository
from app.services.parser import XMLParser
from app.services.document_builder import DocumentBuilder
from app.services.embedding import EmbeddingService
from app.repositories.search_repository import SearchRepository


class DailyIndexWorker:

    def __init__(self):

        self.embedder = EmbeddingService()
        self.repository = SearchRepository()

    def run(self):

        print("=" * 60)
        print("DAILY INDEX STARTED")
        print("=" * 60)

        rows = ArticleRepository.get_new_articles()

        if not rows:
            print("No New Articles Found")
            return

        articles = []
        documents = []

        for row in rows:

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

            show_progress_bar=False

        )

        self.repository.upsert(
            articles,
            embeddings
        )

        print(f"Indexed {len(articles)} Articles")

        print("=" * 60)