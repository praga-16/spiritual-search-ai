from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(

    title="Spiritual AI Search",

    version="1.0"

)

app.include_router(router)