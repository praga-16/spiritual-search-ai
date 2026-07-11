import json
import os


class TransliterationService:

    def __init__(self):

        path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "resources",
            "transliteration.json"
        )

        with open(path, encoding="utf-8") as f:
            self.words = json.load(f)

    def convert(self, query: str):

        tokens = query.lower().split()

        output = []

        for token in tokens:

            output.append(
                self.words.get(token, token)
            )

        return " ".join(output)