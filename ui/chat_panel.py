from __future__ import annotations

import streamlit as st

from core.compare import compare_sources, is_compare_query


def render_chat_history(messages: list[dict]) -> None:
    for message in messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("Sources"):
                    for source in message["sources"]:
                        st.write(
                            f"{source.get('source')} | page {source.get('page')} | {source.get('excerpt')}"
                        )


def render_compare_block(question: str, sources: list[dict]) -> None:
    if not is_compare_query(question):
        return
    grouped = compare_sources(sources)
    st.markdown("### Compare Mode")
    for source_name, source_entries in grouped.items():
        st.markdown(f"**{source_name}**")
        for entry in source_entries:
            st.write(f"Page {entry.get('page')}: {entry.get('excerpt')}")
