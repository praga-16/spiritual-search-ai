import re


class LanguageService:

    TAMIL = re.compile(r"[\u0B80-\u0BFF]")

    @staticmethod
    def detect(text: str):

        if LanguageService.TAMIL.search(text):
            return "ta"

        if text.isascii():
            return "en"

        return "unknown"