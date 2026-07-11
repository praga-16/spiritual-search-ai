from typing import List, Dict


class ResponseBuilder:

    @staticmethod
    def build(results: List[Dict]):

        response = []

        for item in results:

            response.append({

                "refid": item.get("refid"),

                "cn_id": item.get("cn_id"),

                "title": item.get("title"),

                "category": item.get("category", ""),

                "deeplink": item.get("deeplink"),

                "language": item.get("lang"),

                "image": item.get("image"),

                "score": round(float(item.get("final_score", 0.0)), 4)

            })

        return {

            "count": len(response),

            "results": response

        }