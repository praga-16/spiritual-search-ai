from pydantic import BaseModel


class SearchRequest(BaseModel):
    query: str
    top_k: int = 20


class SearchResult(BaseModel):
    refid: int
    cn_id: int | None = None
    title: str
    category: str
    deeplink: str
    language: str | None = None
    image: str | None = None
    score: float


class SearchResponse(BaseModel):
    count: int
    results: list[SearchResult]


class ClickRequest(BaseModel):
    query: str
    refid: int
    position: int
    
class SuggestionResponse(BaseModel):
    suggestions: list[str]