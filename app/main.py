from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.endpoints.file import router as file_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("FastAPI начал работу")
    yield
    print("FastAPI завершил работу.")


app = FastAPI(lifespan=lifespan)
app.include_router(file_router)
