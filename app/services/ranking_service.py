class RankingService:

    TITLE_WEIGHT = 0.45
    SEMANTIC_WEIGHT = 0.30
    KEYWORD_WEIGHT = 0.20
    CATEGORY_WEIGHT = 0.05

    def rerank(
        self,
        query,
        semantic_results,
        keyword_results
    ):

        query = query.lower().strip()

        merged = {}

        # -----------------------------
        # Semantic Results
        # -----------------------------
        for item in semantic_results:

            payload = item.payload

            refid = payload["refid"]

            title = payload.get("title", "")
            category = payload.get("category", "")

            title_lower = title.lower()
            category_lower = category.lower()

            # -----------------------------
            # Title Score
            # -----------------------------
            title_score = 0

            if title_lower == query:
                title_score = 3

            elif title_lower.startswith(query):
                title_score = 2

            elif query in title_lower:
                title_score = 1

            # -----------------------------
            # Category Score
            # -----------------------------
            category_score = 1 if query in category_lower else 0

            merged[refid] = {

                **payload,

                "semantic_score": item.score,

                "keyword_score": 0,

                "title_score": title_score,

                "category_score": category_score

            }

        # -----------------------------
        # Keyword Results
        # -----------------------------
        for row in keyword_results:

            refid = row.refid

            if refid not in merged:

                title = row.cn_title or ""

                title_lower = title.lower()

                title_score = 0

                if title_lower == query:
                    title_score = 3

                elif title_lower.startswith(query):
                    title_score = 2

                elif query in title_lower:
                    title_score = 1

                merged[refid] = {

                    "refid": row.refid,

                    "cn_id": getattr(row, "cn_id", None),

                    "title": row.cn_title,

                    "category": "",

                    "deeplink": row.deeplink,

                    "lang": row.lang,

                    "semantic_score": 0,

                    "keyword_score": 3,

                    "title_score": title_score,

                    "category_score": 0

                }

            else:

                merged[refid]["keyword_score"] = 3

        # -----------------------------
        # Final Score
        # -----------------------------
        for item in merged.values():

            item["final_score"] = (

                item["semantic_score"] * self.SEMANTIC_WEIGHT +

                item["keyword_score"] * self.KEYWORD_WEIGHT +

                item["title_score"] * self.TITLE_WEIGHT +

                item["category_score"] * self.CATEGORY_WEIGHT

            )

        return sorted(

            merged.values(),

            key=lambda x: x["final_score"],

            reverse=True

        )