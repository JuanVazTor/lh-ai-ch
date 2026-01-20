from fastapi import APIRouter, Depends, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas import SearchResult

router = APIRouter()


@router.get("/search")
async def search_documents(
    q: str = Query(..., min_length=1, max_length=200),
    db: AsyncSession = Depends(get_db),
):
    escaped_q = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    query = text(
        "SELECT id, filename, content FROM documents WHERE content ILIKE :pattern"
    )
    result = await db.execute(query, {"pattern": f"%{escaped_q}%"})
    rows = result.fetchall()

    results = []
    for row in rows:
        content = row[2] or ""
        snippet = content[:200] + "..." if len(content) > 200 else content
        results.append(
            SearchResult(
                id=row[0],
                filename=row[1],
                snippet=snippet,
            )
        )

    return results
