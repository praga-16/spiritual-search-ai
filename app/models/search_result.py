from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:

    refid: int

    cn_id: int

    title: str

    category: Optional[str]

    deeplink: str

    lang: str

    image: Optional[str]

    semantic_score: float = 0.0

    keyword_score: float = 0.0

    popularity_score: float = 0.0

    freshness_score: float = 0.0

    final_score: float = 0.0