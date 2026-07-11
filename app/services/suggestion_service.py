from app.repositories.suggestion_repository import SuggestionRepository


class SuggestionService:

    def suggest(self, query):

        query = query.strip()

        if len(query) < 2:
            return []

        rows = SuggestionRepository.suggest(query)

        seen = set()
        suggestions = []

        for item in rows:

            if item not in seen:

                seen.add(item)

                suggestions.append(item)

        return suggestions