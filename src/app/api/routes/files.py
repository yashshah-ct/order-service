from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import PlainTextResponse

router = APIRouter(prefix="/files", tags=["files"])

BASE_DIR = Path("/app/data")


@router.get("/{file_path:path}", response_class=PlainTextResponse)
async def read_file(file_path: str):
    full_path = BASE_DIR / file_path
    if not full_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    if full_path.is_dir():
        raise HTTPException(status_code=400, detail="Not a file")
    return full_path.read_text()
