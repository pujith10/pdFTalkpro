from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from langchain_community.chat_models import ChatOllama
from langchain_community.llms import Ollama
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate

from core.models import AnswerPayload
from core.retriever import build_hybrid_retriever
from core.settings import settings

try:
    from langchain_openai import ChatOpenAI
except Exception:  # pragma: no cover
    ChatOpenAI = None


PROMPT_TEMPLATE = PromptTemplate.from_template(
    """
You are pdfTalk Pro, a grounded document assistant.
Answer only from the supplied context.
If the answer is not supported by the documents, say "Not found in documents."
Always cite page numbers and source file names inline.

Conversation history:
{chat_history}

Context:
{context}

Question:
{question}
""".strip()
)


SUGGESTION_TEMPLATE = PromptTemplate.from_template(
    """
You generate exactly three concise follow-up questions a user might ask next
about the same documents. Return one question per line, no numbering.

Question: {question}
Answer: {answer}
""".strip()
)


@dataclass
class ChatTurn:
    question: str
    answer: str


class PDFTalkRAG:
    def __init__(self, index, chunks: list[Document]) -> None:
        self.index = index
        self.chunks = chunks
        self.retriever = build_hybrid_retriever(index, chunks, k=5)
        self.chat_history: list[ChatTurn] = []
        self._llm = self._build_llm()

    def _build_llm(self):
        if settings.openai_api_key and ChatOpenAI is not None:
            try:
                return ChatOpenAI(model=settings.openai_model, api_key=settings.openai_api_key, temperature=0)
            except Exception:
                pass
        try:
            return ChatOllama(model=settings.ollama_model, temperature=0)
        except Exception:
            return Ollama(model=settings.ollama_model)

    def ask(self, question: str) -> AnswerPayload:
        docs = self._retrieve(question)
        context = self._render_context(docs)
        history = self._render_history()
        prompt = PROMPT_TEMPLATE.format(context=context, question=question, chat_history=history)
        answer = self._invoke(prompt)
        suggestions = self._suggest(question, answer)
        confidence = min(1.0, max(0.1, len(docs) / 5))
        sources = self._serialize_sources(docs)
        self.chat_history.append(ChatTurn(question=question, answer=answer))
        self.chat_history = self.chat_history[-10:]
        return AnswerPayload(
            question=question,
            answer=answer,
            sources=sources,
            confidence=confidence,
            suggestions=suggestions,
        )

    def _retrieve(self, question: str) -> list[Document]:
        if hasattr(self.retriever, "invoke"):
            return list(self.retriever.invoke(question))
        if hasattr(self.retriever, "get_relevant_documents"):
            return list(self.retriever.get_relevant_documents(question))
        raise AttributeError("Retriever does not support invoke() or get_relevant_documents().")

    def _invoke(self, prompt: str) -> str:
        response = self._llm.invoke(prompt)
        if hasattr(response, "content"):
            return str(response.content).strip()
        return str(response).strip()

    def _suggest(self, question: str, answer: str) -> list[str]:
        try:
            raw = self._invoke(SUGGESTION_TEMPLATE.format(question=question, answer=answer))
            suggestions = [line.strip("- ").strip() for line in raw.splitlines() if line.strip()]
            return suggestions[:3]
        except Exception:
            return []

    def _render_context(self, docs: list[Document]) -> str:
        lines = []
        for doc in docs:
            lines.append(
                f"[source={doc.metadata.get('source')} page={doc.metadata.get('page')}] {doc.page_content}"
            )
        return "\n\n".join(lines)

    def _render_history(self) -> str:
        if not self.chat_history:
            return "No prior turns."
        return "\n".join(
            f"User: {turn.question}\nAssistant: {turn.answer}"
            for turn in self.chat_history[-10:]
        )

    def _serialize_sources(self, docs: list[Document]) -> list[dict[str, Any]]:
        sources = []
        for doc in docs:
            excerpt = doc.page_content[:240].strip()
            sources.append(
                {
                    "page": doc.metadata.get("page"),
                    "source": doc.metadata.get("source"),
                    "excerpt": excerpt,
                }
            )
        return sources
