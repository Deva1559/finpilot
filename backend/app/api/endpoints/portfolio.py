from fastapi import APIRouter, UploadFile, File, HTTPException
import csv
import io
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
import os

router = APIRouter()

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )

@router.post("/analyze")
async def analyze_portfolio(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    try:
        contents = await file.read()
        decoded = contents.decode('utf-8')
        reader = csv.DictReader(io.StringIO(decoded))
        holdings = list(reader)
        
        # In a real app, we would query live prices and determine sectors. 
        # For this prototype, we'll ask Gemini to infer sectors and provide risk analysis based on the tickers.
        holdings_str = "\\n".join([f"{row.get('Ticker', row.get('ticker', ''))}: {row.get('Quantity', row.get('quantity', ''))} shares" for row in holdings])
        
        llm = get_llm()
        prompt = PromptTemplate.from_template(
            "Act as an expert portfolio manager. I have the following portfolio holdings:\\n"
            "{holdings}\\n\\n"
            "1. Group these into GICS sectors and estimate the percentage allocation (make sure it totals 100%).\\n"
            "2. Identify any concentration risks.\\n"
            "3. Suggest 1 sentence of actionable AI advice to improve diversification.\\n\\n"
            "Format the output strictly as JSON with this exact schema: "
            "{{\"allocation\": [{{\"name\": \"Sector Name\", \"value\": 45}}], \"diversification\": \"string\", \"concentration_risk\": \"string\", \"ai_suggestion\": \"string\"}}"
        )
        
        response = llm.invoke(prompt.format(holdings=holdings_str))
        
        # The LLM will return a JSON string, which we can just pass back to the frontend.
        # Ensure we strip backticks if it formatted it as markdown
        raw_json = response.content.replace("```json", "").replace("```", "").strip()
        
        import json
        try:
            parsed = json.loads(raw_json)
        except:
            # Fallback if LLM didn't return perfect JSON
            parsed = {
                "allocation": [{"name": "Equities", "value": 100}],
                "diversification": "Could not parse specific diversification.",
                "concentration_risk": "Analysis failed.",
                "ai_suggestion": "Try uploading a cleaner CSV with Ticker and Quantity headers."
            }
            
        return {
            "message": "Portfolio analyzed successfully",
            "analysis": parsed
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
