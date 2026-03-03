from multiprocessing import Process
import os
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Document, ProcessingStatus
from app.schemas import DocumentResponse, DocumentDetail
from app.services.pdf_processor import PDFProcessingError, extract_text_from_pdf
from app.config import settings

router = APIRouter()


@router.post("/documents")
async def upload_document(file: UploadFile, db: AsyncSession = Depends(get_db)):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)

    if (file.content_type != 'application/pdf'):
        raise HTTPException(status_code=400, detail=f"Only 'application/pdf' type is supported.")

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    file_size = len(content)
    document = Document(
        filename=file.filename,
        content=None,
        file_size=file_size,
        page_count=None,
    )
    db.add(document)
    await db.flush()

    processing_status = ProcessingStatus(
        document_id=document.id,
        status="processing",
        processed_at=datetime.utcnow(),
    )
    db.add(processing_status)
    await db.flush()

    try:
        text_content, page_count = await extract_text_from_pdf(file_path)
        document.content = text_content
        document.page_count = page_count
    
        processing_status.status = "completed"
        processing_status.processed_at = datetime.utcnow()
        
        await db.commit()
        
        return {"id": document.id, "filename": document.filename}
    ## TODO: resolve code duplication?
    except PDFProcessingError as e:
        processing_status.status = "failed"
        processing_status.error_message = str(e)
        processing_status.processed_at = datetime.utcnow()
        await db.commit()
        
        raise HTTPException(status_code=422, detail=f"Failed to process PDF: {str(e)}")
    except Exception as e:
        processing_status.status = "failed"
        processing_status.error_message = str(e)
        processing_status.processed_at = datetime.utcnow()
        await db.commit()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents")
async def list_documents(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document)
        .options(
            selectinload(Document.tags),
            selectinload(Document.processing_status),
        )
    )
    documents = result.scalars().all()

    response = []
    for doc in documents:
        response.append(
            DocumentResponse(
                id=doc.id,
                filename=doc.filename,
                file_size=doc.file_size,
                page_count=doc.page_count,
                tags=doc.tags,
                status=(doc.processing_status.status if doc.processing_status and doc.processing_status.status else "unknown"),
                created_at=doc.created_at,
            )
        )

    return response


@router.get("/documents/{document_id}")
async def get_document(document_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Document).where(Document.id == document_id)
        .options(
            selectinload(Document.tags),
            selectinload(Document.processing_status),
        )
    )
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    status_result = await db.execute(
        select(ProcessingStatus).where(ProcessingStatus.document_id == document.id)
    )
    status = status_result.scalar_one_or_none()

    return DocumentDetail(
        id=document.id,
        filename=document.filename,
        content=document.content,
        file_size=document.file_size,
        page_count=document.page_count,
        tags=document.tags,
        status=(document.processing_status.status if document.processing_status and document.processing_status.status else "unknown"),
        created_at=document.created_at,
    )


@router.delete("/documents/{document_id}")
async def delete_document(document_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    status_result = await db.execute(
        select(ProcessingStatus).where(ProcessingStatus.document_id == document.id)
    )
    status = status_result.scalar_one_or_none()
    if status:
        await db.delete(status)

    await db.delete(document)
    await db.commit()

    return {"message": "Document deleted"}
