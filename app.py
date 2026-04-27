from __future__ import annotations

from pathlib import Path

import streamlit as st

from core.embedder import build_index
from core.pipeline import DocumentPipeline
from core.rag_chain import PDFTalkRAG
from core.settings import settings
from export.report_builder import build_session_report
from sharing.share_manager import save_insight
from ui.chat_panel import render_chat_history, render_compare_block
from ui.sidebar import render_sidebar


def inject_css() -> None:
    css_path = Path("ui/styles.css")
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def init_state() -> None:
    st.session_state.setdefault("messages", [])
    st.session_state.setdefault("processed_docs", [])
    st.session_state.setdefault("rag", None)
    st.session_state.setdefault("last_answer", None)


def main() -> None:
    st.set_page_config(page_title="pdfTalk Pro", page_icon="📄", layout="wide")
    inject_css()
    init_state()

    st.markdown(
        """
        <div class="pdftalk-hero">
          <h1>pdfTalk Pro</h1>
          <p>Ask grounded questions across PDFs, Word, PPTX and Website URLs.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sidebar_state = render_sidebar()
    pipeline = DocumentPipeline(enable_ocr=sidebar_state["enable_ocr"])

    # Process files and URLs
    new_docs = []
    
    # Check for URL input
    if sidebar_state.get("url_input"):
        url = sidebar_state["url_input"]
        # Simple check to avoid reprocessing the same URL in the same session easily
        if not any(doc.filename == url for doc in st.session_state["processed_docs"]):
             with st.spinner(f"Extracting content from {url}..."):
                try:
                    url_doc = pipeline.process_url(url)
                    new_docs.append(url_doc)
                except Exception as e:
                    st.error(f"Error processing URL: {e}")

    # Check for uploaded files
    if sidebar_state["uploaded_files"]:
        existing_filenames = {doc.filename for doc in st.session_state["processed_docs"]}
        for uploaded in sidebar_state["uploaded_files"]:
            if uploaded.name not in existing_filenames:
                with st.spinner(f"Processing {uploaded.name}..."):
                    try:
                        item = pipeline.process_uploaded_bytes(
                            filename=uploaded.name,
                            raw=uploaded.getvalue(),
                            upload_dir=settings.data_dir / "uploads",
                        )
                        new_docs.append(item)
                    except Exception as e:
                        st.error(f"Error processing {uploaded.name}: {e}")

    if new_docs:
        st.session_state["processed_docs"].extend(new_docs)
        combined_chunks = [chunk for doc in st.session_state["processed_docs"] for chunk in doc.chunks]
        combined_index = build_index(combined_chunks, settings.index_dir / "combined")
        st.session_state["rag"] = PDFTalkRAG(index=combined_index, chunks=combined_chunks)

    if st.session_state["processed_docs"]:
        with st.expander("Document Health", expanded=False):
            for doc in st.session_state["processed_docs"]:
                st.write(
                    f"{doc.filename}: score={doc.health['score']} "
                    f"text={doc.health['text_completeness']} "
                    f"ocr={doc.health['ocr_coverage']}"
                )
                for warning in doc.health["warnings"]:
                    st.caption(warning)

    render_chat_history(st.session_state["messages"])

    question = st.chat_input("Ask about your documents")
    if question:
        rag: PDFTalkRAG | None = st.session_state.get("rag")
        if rag is None:
            st.warning("Upload at least one document before asking a question.")
        else:
            st.session_state["messages"].append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                try:
                    with st.spinner("Reasoning over your documents..."):
                        answer = rag.ask(question)
                except Exception as exc:
                    message = (
                        "The local AI model is not ready yet. "
                        "Start Ollama and make sure a model like `tinyllama` or `llama3` is installed."
                    )
                    st.error(message)
                    st.caption(str(exc))
                else:
                    st.markdown(answer.answer)
                    render_compare_block(question, answer.sources)
                    if answer.suggestions:
                        st.markdown("**Suggested follow-ups**")
                        for suggestion in answer.suggestions:
                            st.caption(suggestion)
                    with st.expander("Sources", expanded=False):
                        for source in answer.sources:
                            st.write(
                                f"{source.get('source')} | page {source.get('page')} | {source.get('excerpt')}"
                            )

                    st.session_state["messages"].append(
                        {
                            "role": "assistant",
                            "content": answer.answer,
                            "sources": answer.sources,
                        }
                    )
                    st.session_state["last_answer"] = answer

    answer = st.session_state.get("last_answer")
    if answer:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Share Insight"):
                link = save_insight(
                    query=answer.question,
                    answer=answer.answer,
                    sources=answer.sources,
                    public=sidebar_state["share_public"],
                )
                st.success(f"Insight saved: {link}")
        with col2:
            if st.button("Export Report"):
                report_path = build_session_report(
                    question=answer.question,
                    answer=answer.answer,
                    sources=answer.sources,
                    output_path=settings.report_dir / "latest-session-report.pdf",
                )
                st.success(f"Report created at {report_path}")


if __name__ == "__main__":
    main()
