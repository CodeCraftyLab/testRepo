from fastapi import FastAPI
from app.routes import router

app = FastAPI(title="Todo API")

app.include_router(router)
