
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator

from .document_loader import load_policy_chunks
from .vector_store import PolicyVectorStore
from .rag_answering import answer_with_gemini

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent
POLICY_DIR = BASE_DIR / "policies"
VECTOR_DB_DIR = BASE_DIR / "chroma_db"

chunks = load_policy_chunks(POLICY_DIR)

if not chunks:
    raise RuntimeError("No policy sections found.")

# Open the existing vector database without rebuilding it.
vector_store = PolicyVectorStore(
    chunks=[],
    persist_dir=VECTOR_DB_DIR,
    rebuild=False,
)

app = FastAPI(
    title="Company Policy Q&A Assistant",
    version="2.0.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content={
            "error": "question must be a non-empty string of 1 to 1000 characters"
        },
    )


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)

    @field_validator("question")
    @classmethod
    def question_not_blank(cls, value):
        if not value.strip():
            raise ValueError("question must not be empty")
        return value


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask")
def ask(payload: AskRequest):
    try:
        retrieved = vector_store.search(
            payload.question,
            top_k=8,
        )

        result = answer_with_gemini(
            payload.question,
            retrieved,
        )

        return {
            "question": payload.question,
            "answered": result["answered"],
            "answer": result["answer"],
            "citations": result["citations"],
        }

    except Exception as exc:
        print(f"Request processing error: {exc}")

        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal processing error"
            },
        )
