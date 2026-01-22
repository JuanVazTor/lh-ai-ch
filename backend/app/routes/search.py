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
    pattern = f"%{escaped_q}%"

    query = text("""
        SELECT DISTINCT d.id, d.filename, d.content,
            (SELECT string_agg(t.name, ', ')
             FROM tags t
             JOIN document_tags dt ON dt.tag_id = t.id
             WHERE dt.document_id = d.id) as tag_names
        FROM documents d
        LEFT JOIN document_tags dt ON dt.document_id = d.id
        LEFT JOIN tags t ON t.id = dt.tag_id
        WHERE d.content ILIKE :pattern
           OR d.filename ILIKE :pattern
           OR t.name ILIKE :pattern
    """)
    result = await db.execute(query, {"pattern": pattern})
    rows = result.fetchall()

    results = []
    for row in rows:
        content = row[2] or ""
        tag_names = row[3] or ""
        
        if tag_names and escaped_q.lower() in tag_names.lower():
            snippet = f"Tags: {tag_names}"
        else:
            snippet = content[:200] + "..." if len(content) > 200 else content
        
        results.append(
            SearchResult(
                id=row[0],
                filename=row[1],
                snippet=snippet,
            )
        )

    return results
