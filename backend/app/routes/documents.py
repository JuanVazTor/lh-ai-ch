import os
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Document, ProcessingStatus, Tag, _utc_now
from app.schemas import DocumentResponse, DocumentDetail, TagResponse, TagBrief
from app.services.pdf_processor import extract_text_from_pdf
from app.config import settings

router = APIRouter()


@router.post("/documents")
async def upload_document(file: UploadFile, db: AsyncSession = Depends(get_db)):
    filename = (file.filename or "").strip()
    content_type = (file.content_type or "").lower()
    if not filename.lower().endswith(".pdf") and content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    temp_name = f"{uuid.uuid4().hex}.pdf"
    file_path = os.path.join(settings.UPLOAD_DIR, temp_name)

    file_size = 0
    try:
        with open(file_path, "wb") as f:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                file_size += len(chunk)
                if file_size > settings.MAX_UPLOAD_BYTES:
                    raise HTTPException(status_code=413, detail="File too large")
                f.write(chunk)

        if file_size == 0:
            raise HTTPException(status_code=400, detail="Empty file")

        try:
            text_content, page_count = await extract_text_from_pdf(file_path)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
    finally:
        try:
            await file.close()
        finally:
            if os.path.exists(file_path):
                try:
                    os.remove(file_path)
                except OSError:
                    pass

    document = Document(
        filename=filename or "upload.pdf",
        content=text_content,
        file_size=file_size,
        page_count=page_count,
    )
    db.add(document)
    await db.flush()

    processing_status = ProcessingStatus(
        document_id=document.id,
        status="completed",
        processed_at=_utc_now(),
    )
    db.add(processing_status)
    await db.commit()
    await db.refresh(document)

    return {"id": document.id, "filename": document.filename}


@router.get("/documents")
async def list_documents(
    tag: Optional[str] = Query(None, description="Filter documents by tag name"),
    db: AsyncSession = Depends(get_db),
):
    query = select(Document).options(
        selectinload(Document.processing_status),
        selectinload(Document.tags),
    )

    if tag:
        query = query.join(Document.tags).where(Tag.name == tag)

    result = await db.execute(query)
    documents = result.scalars().unique().all()

    response = []
    for doc in documents:
        status = doc.processing_status
        response.append(
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                file_size=doc.file_size,
                page_count=doc.page_count,
                status=status.status if status else "unknown",
                created_at=doc.created_at,
                tags=[TagBrief(id=t.id, name=t.name) for t in doc.tags],
            )
        )

    return response


@router.get("/documents/{document_id}")
async def get_document(document_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id)
        .options(
            selectinload(Document.processing_status),
            selectinload(Document.tags),
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    status = document.processing_status

    return DocumentDetail(
        id=document.id,
        filename=document.filename,
        content=document.content,
        file_size=document.file_size,
        page_count=document.page_count,
        status=status.status if status else "unknown",
        created_at=document.created_at,
        tags=[TagBrief(id=t.id, name=t.name) for t in document.tags],
    )


@router.delete("/documents/{document_id}")
async def delete_document(document_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(document)
    await db.commit()

    return {"message": "Document deleted"}


@router.get("/tags")
async def list_tags(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Tag).order_by(Tag.name))
    tags = result.scalars().all()
    return [TagResponse(id=t.id, name=t.name, created_at=t.created_at) for t in tags]


@router.post("/documents/{document_id}/tags")
async def add_tag_to_document(
    document_id: int,
    tag_name: str = Query(..., min_length=1, max_length=100),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id)
        .options(selectinload(Document.tags))
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    normalized_name = tag_name.strip().lower()
    if not normalized_name:
        raise HTTPException(status_code=400, detail="Tag name cannot be empty")

    tag_result = await db.execute(select(Tag).where(Tag.name == normalized_name))
    tag = tag_result.scalar_one_or_none()

    if not tag:
        tag = Tag(name=normalized_name)
        db.add(tag)
        await db.flush()

    if tag not in document.tags:
        document.tags.append(tag)
        await db.commit()

    return {"message": f"Tag '{normalized_name}' added to document", "tag_id": tag.id}


@router.delete("/documents/{document_id}/tags/{tag_id}")
async def remove_tag_from_document(
    document_id: int,
    tag_id: int,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document)
        .where(Document.id == document_id)
        .options(selectinload(Document.tags))
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    tag_result = await db.execute(select(Tag).where(Tag.id == tag_id))
    tag = tag_result.scalar_one_or_none()

    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    if tag in document.tags:
        document.tags.remove(tag)
        await db.commit()

    return {"message": "Tag removed from document"}
