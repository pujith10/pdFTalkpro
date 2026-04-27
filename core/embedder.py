from __future__ import annotations

from pathlib import Path

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=EMBED_MODEL)


def build_index(chunks: list[Document], save_path: str | Path) -> FAISS:
    index = FAISS.from_documents(chunks, get_embeddings())
    path = Path(save_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    index.save_local(str(path))
    return index


def load_index(save_path: str | Path) -> FAISS:
    return FAISS.load_local(
        str(save_path),
        get_embeddings(),
        allow_dangerous_deserialization=True,
    )
