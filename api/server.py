from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="pdfTalk Pro API")


class QueryRequest(BaseModel):
    index_path: str
    question: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/query")
def query_documents(payload: QueryRequest) -> dict:
    from core.embedder import load_index
    from core.rag_chain import PDFTalkRAG

    path = Path(payload.index_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Index not found")

    index = load_index(path)
    docs = index.similarity_search(payload.question, k=5)
    rag = PDFTalkRAG(index=index, chunks=docs)
    answer = rag.ask(payload.question)
    return {
        "question": answer.question,
        "answer": answer.answer,
        "sources": answer.sources,
        "confidence": answer.confidence,
    }
