from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

# from app.api.endpoints.file import router as file_router
# from app.database.session import create_tables
# from app.services.scheduler import get_scheduler
from app.tasks.analytics import task


@asynccontextmanager
async def lifespan(app: FastAPI):
    # await create_tables()
    # scheduler = get_scheduler()
    # scheduler.add_job(task, "cron", hour='0-5')
    # scheduler.start()
    await task()
    yield
    print("FastAPI завершил работу.")


app = FastAPI(lifespan=lifespan)
# app.include_router(file_router)

uvicorn.run(app=app)