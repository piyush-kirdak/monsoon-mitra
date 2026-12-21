
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

# Import our existing AI agent
from src.agent import ask_agent

app = FastAPI(
    title="Monsoon Mitra API",
    description="AI-powered rainfall and weather assistant",
    version="1.0.0"
)

# React frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class QuestionRequest(BaseModel):
    question: str

@app.get("/")
def home():
    return {
        "message": "Welcome to Monsoon Mitra API"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Monsoon Mitra"
    }

# AI question endpoint

@app.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:
        result = ask_agent(question)

        print("RESULT:", repr(result))
        print("RESULT TYPE:", type(result))

        if isinstance(result, str):
            return {
                "question": question,
                "answer": result,
                "source_type": "none",
                "sources": [],
                "timestamp": None
            }

        if not isinstance(result, dict):
            raise TypeError(
                f"Unexpected result type: {type(result)}"
            )

        return {
            "question": question,
            **result
        }

    except Exception as error:
        logger.exception("API ERROR")
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )
