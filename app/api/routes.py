from fastapi import APIRouter

from app.api.schemas import *

from app.services.search_service import SearchService
from app.services.analytics_service import AnalyticsService
from app.services.suggestion_service import SuggestionService

suggestion_service = SuggestionService()

router = APIRouter()

service = SearchService()


@router.post(
    "/search",
    response_model=SearchResponse
)
def search(request: SearchRequest):

    return service.search(
        request.query,
        request.top_k
    )


@router.post("/click")
def click(request: ClickRequest):

    AnalyticsService.log_click(
        query=request.query,
        refid=request.refid,
        position=request.position
    )

    return {
        "message": "Click logged successfully"
    }



@router.get(
    "/suggest",
    response_model=SuggestionResponse
)
def suggest(query: str):

    suggestions = suggestion_service.suggest(query)

    return {

        "suggestions": suggestions

    }