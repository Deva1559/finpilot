from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from sqlalchemy.orm import Session
import os
import shutil
import json
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.db.session import get_db
from app.models.document import UploadedReport
from app.services.rag.pipeline import process_and_store_pdf, retrieve_context

router = APIRouter()


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )


SUMMARY_PROMPT = PromptTemplate.from_template(
    "You are a financial report analyst. Based on the following excerpts from {ticker}'s "
    "annual report / financial statement, produce a JSON object with this exact schema:\n"
    "{{\"executive_summary\": \"string\", \"key_highlights\": [\"string\"], \"risks\": [\"string\"], "
    "\"opportunities\": [\"string\"], \"financial_health_score\": 0}}\n\n"
    "financial_health_score is your own 0-100 estimate based on the excerpts.\n\n"
    "Excerpts:\n{context}"
)


@router.post("/upload-report")
async def upload_report(ticker: str = Form(...), file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    ticker = ticker.upper()
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    temp_path = os.path.join(temp_dir, file.filename)

    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # 1. Chunk + embed + store in Pinecone
        store_result = process_and_store_pdf(temp_path, ticker)

        # 2. Retrieve representative chunks and ask Gemini to summarize (RAG step that was previously unused)
        context_chunks = retrieve_context(
            f"Summarize key financial highlights, risks, and opportunities for {ticker}", ticker, k=6
        )
        context_text = "\n---\n".join(context_chunks)

        llm = get_llm()
        raw = llm.invoke(SUMMARY_PROMPT.format(ticker=ticker, context=context_text)).content
        raw = raw.replace("```json", "").replace("```", "").strip()
        try:
            summary = json.loads(raw)
        except Exception:
            summary = {
                "executive_summary": raw,
                "key_highlights": [],
                "risks": [],
                "opportunities": [],
                "financial_health_score": 50,
            }

        record = UploadedReport(
            filename=file.filename,
            file_type="pdf",
            extracted_summary=json.dumps(summary),
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "message": "Report processed successfully",
            "ticker": ticker,
            "report_id": record.id,
            "ingestion": store_result,
            "summary": summary,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.get("/{report_id}")
async def get_report(report_id: int, db: Session = Depends(get_db)):
    record = db.query(UploadedReport).filter(UploadedReport.id == report_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Report not found.")
    return {
        "id": record.id,
        "filename": record.filename,
        "summary": json.loads(record.extracted_summary) if record.extracted_summary else None,
        "created_at": record.created_at,
    }
