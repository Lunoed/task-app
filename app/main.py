import logging

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routers.tasks import router as task_router


logging.basicConfig(
    level=logging.WARNING,
    format="%(levelname)s %(name)s %(message)s"
)
logger = logging.getLogger("tasks")

app = FastAPI(title="Task App")
app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(task_router)


@app.get("/")
async def index() -> dict[str, str]:
    logger.debug("index_started")
    message = "FastAPI работает"
    logger.info("response_prepared message_len=%s", len(message))
    return {"message": message}

