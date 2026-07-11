from app.services.transliterator import Transliterator


class DocumentBuilder:

    MAX_PARAGRAPHS = 3
    MAX_BULLETS = 5
    MAX_CHARS = 1800

    @staticmethod
    def build(article):

        parts = []

        if article.title:
            parts.append(article.title)

        if article.subtitle:
            parts.extend(article.subtitle[:2])

        if article.paragraphs:
            parts.extend(
                article.paragraphs[:DocumentBuilder.MAX_PARAGRAPHS]
            )

        if article.bullets:
            parts.extend(
                article.bullets[:DocumentBuilder.MAX_BULLETS]
            )

        if article.hints:
            parts.extend(article.hints)

        tamil_text = "\n".join(parts)

        tanglish = Transliterator.tamil_to_tanglish(
            tamil_text
        )

        article.search_text = (
            tamil_text
            + "\n\n"
            + tanglish
        )[:DocumentBuilder.MAX_CHARS]

        return article