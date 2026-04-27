from __future__ import annotations

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from core.models import ExtractedPage


def chunk_pages(
    pages: list[ExtractedPage],
    chunk_size: int = 500,
    chunk_overlap: int = 100,
) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    documents = [
        Document(
            page_content=page.text,
            metadata={"page": page.page, "source": page.source},
        )
        for page in pages
        if page.text.strip()
    ]
    return splitter.split_documents(documents)
