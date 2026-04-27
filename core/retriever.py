from __future__ import annotations

from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document


def build_hybrid_retriever(index: FAISS, chunks: list[Document], k: int = 5) -> EnsembleRetriever:
    bm25 = BM25Retriever.from_documents(chunks)
    bm25.k = max(2, k // 2)
    semantic = index.as_retriever(search_kwargs={"k": k})
    return EnsembleRetriever(retrievers=[semantic, bm25], weights=[0.65, 0.35])
