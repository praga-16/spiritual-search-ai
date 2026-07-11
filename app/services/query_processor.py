from app.services.transliteration_service import TransliterationService


class QueryProcessor:

    def __init__(self):

        self.trans = TransliterationService()

    def process(self, query):

        query = query.strip()

        query = self.trans.convert(query)

        return query