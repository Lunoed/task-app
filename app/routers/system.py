from fastapi import APIRouter, Request, Response, status


router = APIRouter(prefix="/system")


@router.get("/status")
async def get_status() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/check")
async def make_check() -> dict[str, str]:
    return {"check": "started"}


