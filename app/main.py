from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.rag_service import rag_service


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, description="User question")
    top_k: int = Field(default=3, ge=1, le=10, description="Number of chunks to retrieve")


class AskResponse(BaseModel):
    question: str
    answer: str
    retrieved_chunks: list[str]
    sources: list[str]


@asynccontextmanager
async def lifespan(app: FastAPI):
    await rag_service.initialize()
    yield


app = FastAPI(
    title="Imaginary World Encyclopedia API",
    description="RAG-powered encyclopedia for an imaginary world",
    version="2.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok", "chunks_loaded": len(rag_service.chunks)}


@app.post("/ask", response_model=AskResponse)
async def ask(request: AskRequest):
    try:
        result = await rag_service.ask(
            question=request.question,
            top_k=request.top_k,
        )
        return AskResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
