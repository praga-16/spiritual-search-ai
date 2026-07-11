import re
import json
from collections import Counter

from app.repositories.article_repository import ArticleRepository
from app.services.parser import XMLParser
from app.services.document_builder import DocumentBuilder


class VocabularyBuilder:

    MIN_COUNT = 3
    BATCH_SIZE = 500

    def __init__(self):
        self.counter = Counter()

    def tokenize(self, text: str):

        if not text:
            return []

        words = re.findall(
            r"[A-Za-z]+|[\u0B80-\u0BFF]+",
            text.lower()
        )

        return words

    def build(self):

        total = ArticleRepository.count()

        offset = 0

        print(f"\nScanning {total} articles...\n")

        while True:

            rows = ArticleRepository.get_batch(
                offset=offset,
                limit=self.BATCH_SIZE
            )

            if not rows:
                break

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

                text = article.search_text

                words = self.tokenize(text)

                self.counter.update(words)

            offset += len(rows)

            print(f"{offset}/{total}")

        vocabulary = {}

        for word, count in self.counter.items():

            if count < self.MIN_COUNT:
                continue

            language = "ta"

            if re.fullmatch(r"[A-Za-z]+", word):
                language = "en"

            vocabulary[word] = {
                "count": count,
                "language": language
            }

        with open(
            "app/resources/vocabulary.json",
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                vocabulary,
                f,
                ensure_ascii=False,
                indent=4
            )

        print("\nDone.")
        print(f"Unique Words : {len(vocabulary)}")


if __name__ == "__main__":

    VocabularyBuilder().build()