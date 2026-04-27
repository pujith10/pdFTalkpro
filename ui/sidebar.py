from __future__ import annotations

import streamlit as st


def render_sidebar() -> dict:
    st.sidebar.title("pdfTalk Pro")
    st.sidebar.caption("Conversational AI for Professionals")
    uploaded_files = st.sidebar.file_uploader(
        "Upload Documents",
        type=["pdf", "docx", "pptx"],
        accept_multiple_files=True,
    )
    url_input = st.sidebar.text_input("Process Website URL", placeholder="https://example.com")
    enable_ocr = st.sidebar.toggle("Enable OCR", value=True)
    share_public = st.sidebar.toggle("Public share links", value=True)
    st.sidebar.markdown("### Query modes")
    st.sidebar.write("Standard Q&A, compare mode, export, and sharing are enabled.")
    return {
        "uploaded_files": uploaded_files or [],
        "url_input": url_input,
        "enable_ocr": enable_ocr,
        "share_public": share_public,
    }
