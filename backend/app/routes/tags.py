from app.schemas import Tag
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/")
async def search_documents(db: AsyncSession = Depends(get_db)):
    query = text(f"SELECT DISTINCT id, key, label FROM tags")
    result = await db.execute(query)
    rows = result.fetchall()
    response = []

    for tag in rows:
        response.append(
            Tag(
                id=tag.id,
                label=tag.label,
                key=tag.key
            )
        )
    return response
