from bs4 import BeautifulSoup
from app.models.article import Article
import re


class XMLParser:

    @staticmethod
    def clean(text):

        if text is None:
            return ""

        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def parse(
        refid,
        cn_id,
        cn_title,
        deeplink,
        lang,
        xml
    ):

        soup = BeautifulSoup(xml, "xml")

        article = Article(
            refid=refid,
            cn_id=cn_id,
            cn_title=cn_title,
            deeplink=deeplink,
            lang=lang
        )

        if soup.title:
            article.title = XMLParser.clean(
                soup.title.get_text()
            )

        if soup.image:
            article.image = XMLParser.clean(
                soup.image.get_text()
            )

        for tag in soup.find_all("subtitle"):
            article.subtitle.append(
                XMLParser.clean(tag.get_text())
            )

        for tag in soup.find_all("p"):
            article.paragraphs.append(
                XMLParser.clean(tag.get_text(" "))
            )

        for tag in soup.find_all("bullet"):
            article.bullets.append(
                XMLParser.clean(tag.get_text(" "))
            )

        for tag in soup.find_all("caption"):
            article.captions.append(
                XMLParser.clean(tag.get_text())
            )

        for tag in soup.find_all("hint"):
            article.hints.append(
                XMLParser.clean(tag.get_text())
            )

        return article