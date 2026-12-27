"""CampusMind AI — Streamlit frontend for the local syllabus RAG assistant.

Run from the project root:
    streamlit run app/app.py
"""

from __future__ import annotations

import html
import sys
import time
from pathlib import Path
from typing import Any

import streamlit as st

# Ensure both the project root and app directory are importable regardless of
# working directory or how Streamlit loads app/app.py (avoids shadowing `app`).
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
for _path in (str(PROJECT_ROOT), str(APP_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from components.backend import (  # noqa: E402
    DEFAULT_EMBEDDING_MODEL,
    DEFAULT_LLM_MODEL,
    DEFAULT_OLLAMA_BASE_URL,
    check_ollama_status,
    display_llm_name,
    load_document_metadata,
    load_rag_backend,
    query_rag_backend,
    short_embedding_name,
)
from components.styles import (  # noqa: E402
    brand_logo_svg,
    inject_theme,
    render_citation_pills,
    render_error_card,
    render_source_card,
    render_status_pill,
)

SUGGESTED_QUESTIONS = [
    "Which subjects are included in Professional Elective-IV?",
    "Which subjects are included in Professional Elective-V?",
    "In which semester is Generative AI offered?",
    "Explain the artificial intelligence subjects in this curriculum.",
]

st.set_page_config(
    page_title="CampusMind AI — Academic Syllabus Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None
    if "theme" not in st.session_state:
        st.session_state.theme = "light"
    if "input_warning" not in st.session_state:
        st.session_state.input_warning = None


def _reset_chat() -> None:
    st.session_state.messages = []
    st.session_state.pending_question = None
    st.session_state.input_warning = None


def _queue_question(question: str) -> None:
    st.session_state.pending_question = question
    st.session_state.input_warning = None


def _render_sidebar(
    backend: dict[str, Any] | None,
    backend_error: dict[str, str] | None,
    ollama_status: dict[str, Any],
    doc_meta: dict[str, Any],
) -> None:
    llm_model = backend["llm_model"] if backend else DEFAULT_LLM_MODEL
    embed_model = backend["embedding_model"] if backend else DEFAULT_EMBEDDING_MODEL
    llm_label = display_llm_name(llm_model)
    embed_label = short_embedding_name(embed_model)
    page_count = doc_meta["total_pages"]
    chunk_count = backend.get("chunk_count") if backend else None

    with st.sidebar:
        logo = brand_logo_svg(st.session_state.theme)
        st.markdown(
            f"""
            <div class="cm-brand">
                <div class="cm-brand-mark">{logo}</div>
                <div>
                    <div class="cm-brand-title">CampusMind AI</div>
                    <div class="cm-brand-sub">Your AI Academic Companion</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("＋  New Chat", type="primary", use_container_width=True, key="new_chat_btn"):
            _reset_chat()
            st.rerun()

        # Theme switcher
        st.markdown('<div class="cm-section-label">Appearance</div>', unsafe_allow_html=True)
        theme_options = ["Light", "Dark"]
        current_idx = 1 if st.session_state.theme == "dark" else 0
        selected_theme = st.radio(
            "Theme",
            options=theme_options,
            index=current_idx,
            horizontal=True,
            label_visibility="collapsed",
            key="theme_selector",
        )
        new_theme = selected_theme.lower()
        if new_theme != st.session_state.theme:
            st.session_state.theme = new_theme
            st.rerun()

        # System & model status
        st.markdown('<div class="cm-section-label">System Status</div>', unsafe_allow_html=True)
        db_state = "ready" if backend is not None else "error"
        db_label = "ChromaDB" if backend is not None else "Unavailable"
        ollama_pill = render_status_pill(ollama_status["state"], ollama_status["label"])
        db_pill = render_status_pill(db_state, db_label)

        chunk_row = ""
        if chunk_count is not None:
            chunk_row = (
                f'<div class="cm-kv-row">'
                f'<span class="cm-kv-key">Indexed Chunks</span>'
                f'<span class="cm-kv-val">{chunk_count:,}</span>'
                f'</div>'
            )

        st.markdown(
            f"""
            <div class="cm-info-card">
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Model Status</span>
                    <span>{ollama_pill}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Active Model</span>
                    <span class="cm-kv-val">{html.escape(llm_label)}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Embeddings</span>
                    <span class="cm-kv-val">{html.escape(embed_label)}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Vector DB</span>
                    <span>{db_pill}</span>
                </div>
                {chunk_row}
            </div>
            """,
            unsafe_allow_html=True,
        )

        if ollama_status["state"] != "online":
            st.markdown(
                render_error_card(
                    f"Ollama: {ollama_status['label']}",
                    ollama_status["detail"],
                ),
                unsafe_allow_html=True,
            )

        if backend_error is not None:
            st.markdown(
                render_error_card(backend_error["title"], backend_error["message"]),
                unsafe_allow_html=True,
            )

        if st.button("↻  Refresh Status", use_container_width=True, key="refresh_status_btn"):
            check_ollama_status.clear()
            if backend_error is not None:
                st.cache_resource.clear()
            st.rerun()

        # Document info card
        st.markdown('<div class="cm-section-label">Curriculum Document</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="cm-info-card">
                <div class="cm-doc-uni">{html.escape(doc_meta["university"])}</div>
                <div class="cm-doc-course">{html.escape(doc_meta["course"])}</div>
                <div class="cm-doc-tags">
                    <span class="cm-mini-tag">{html.escape(doc_meta["regulation"])}</span>
                    <span class="cm-mini-tag">{html.escape(str(page_count))} PDF pages</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("Document & Retrieval Details", expanded=False):
            extracted_str = (
                f"{doc_meta['extracted_pages']} / {page_count}"
                if doc_meta.get("extracted_pages") is not None
                else str(page_count)
            )
            chars_line = ""
            if doc_meta.get("total_characters") is not None:
                chars_line = (
                    f'<div class="cm-kv-row">'
                    f'<span class="cm-kv-key">Characters</span>'
                    f'<span class="cm-kv-val">{doc_meta["total_characters"]:,}</span>'
                    f'</div>'
                )
            st.markdown(
                f"""
                <div class="cm-kv-row">
                    <span class="cm-kv-key">File</span>
                    <span class="cm-kv-val">{html.escape(doc_meta["document_name"])}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">University</span>
                    <span class="cm-kv-val">{html.escape(doc_meta["university"])}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Regulation</span>
                    <span class="cm-kv-val">{html.escape(doc_meta["regulation"])}</span>
                </div>
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Pages</span>
                    <span class="cm-kv-val">{html.escape(extracted_str)}</span>
                </div>
                {chars_line}
                <div class="cm-kv-row">
                    <span class="cm-kv-key">Retrieval</span>
                    <span class="cm-kv-val">Hybrid (Keyword + Semantic)</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="cm-sidebar-footer">Powered by Local AI</div>',
            unsafe_allow_html=True,
        )


def _render_welcome_screen(doc_meta: dict[str, Any], backend_ready: bool) -> None:
    st.markdown(
        f"""
        <div class="cm-hero">
            <div class="cm-hero-badge">
                {html.escape(doc_meta["university"])} · {html.escape(doc_meta["regulation"])} · {html.escape(str(doc_meta["total_pages"]))} Pages
            </div>
            <h1>Your syllabus. Understood.</h1>
            <p>Ask anything about your AI &amp; Data Science curriculum and get accurate answers backed by PDF sources.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cm-suggestions-label">Suggested questions</div>',
        unsafe_allow_html=True,
    )

    # 2x2 responsive grid of clickable question cards
    for row_start in range(0, len(SUGGESTED_QUESTIONS), 2):
        cols = st.columns(2, gap="small")
        for offset, col in enumerate(cols):
            idx = row_start + offset
            if idx >= len(SUGGESTED_QUESTIONS):
                break
            question = SUGGESTED_QUESTIONS[idx]
            with col:
                st.markdown('<div class="cm-suggest-card">', unsafe_allow_html=True)
                if st.button(
                    question,
                    key=f"suggested_q_{idx}",
                    use_container_width=True,
                    disabled=not backend_ready,
                ):
                    _queue_question(question)
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)


def _render_sources_expander(sources: list[dict[str, Any]]) -> None:
    count = len(sources)
    label = f"View Sources ({count})" if count else "View Sources (0)"
    with st.expander(label, expanded=False):
        if not sources:
            st.markdown(
                '<div class="cm-empty-sources">'
                "No supporting source was retrieved from the syllabus PDF for this response."
                "</div>",
                unsafe_allow_html=True,
            )
            return

        for source in sources:
            st.markdown(render_source_card(source), unsafe_allow_html=True)


def _render_message(msg: dict[str, Any], llm_label: str) -> None:
    role = msg.get("role", "assistant")
    if role == "user":
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown('<span class="cm-role-user"></span>', unsafe_allow_html=True)
            st.markdown(msg.get("content", ""))
        return

    with st.chat_message("assistant", avatar="🎓"):
        st.markdown('<span class="cm-role-assistant"></span>', unsafe_allow_html=True)
        error_info = msg.get("error")
        if error_info:
            st.markdown(
                render_error_card(error_info["title"], error_info["message"]),
                unsafe_allow_html=True,
            )
            return

        st.markdown(msg.get("content", ""))

        sources = msg.get("sources") or []
        citation_html = render_citation_pills(
            sources,
            elapsed_s=msg.get("elapsed_s"),
            model_label=llm_label,
        )
        if citation_html:
            st.markdown(citation_html, unsafe_allow_html=True)

        _render_sources_expander(sources)


def _render_chat_header(llm_label: str) -> None:
    turn_count = sum(1 for m in st.session_state.messages if m.get("role") == "user")
    if turn_count == 0 and st.session_state.pending_question:
        turn_count = 1
    turn_label = "1 question" if turn_count == 1 else f"{turn_count} questions"
    st.markdown(
        f"""
        <div class="cm-chat-header">
            <div class="cm-chat-header-title">Curriculum Assistant</div>
            <div class="cm-chat-header-meta">{html.escape(turn_label)} · {html.escape(llm_label)} · Local RAG</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    _init_session_state()
    inject_theme(st.session_state.theme)

    doc_meta = load_document_metadata()

    # Load existing RAG backend once via Streamlit resource caching.
    with st.spinner("Initializing local CampusMind AI knowledge base..."):
        backend, backend_error = load_rag_backend()

    ollama_base = backend["ollama_base_url"] if backend else DEFAULT_OLLAMA_BASE_URL
    target_model = backend["llm_model"] if backend else DEFAULT_LLM_MODEL
    llm_label = display_llm_name(target_model)

    ollama_status = check_ollama_status(ollama_base, target_model)

    _render_sidebar(backend, backend_error, ollama_status, doc_meta)

    if st.session_state.input_warning:
        st.markdown(
            render_error_card("Empty Question", st.session_state.input_warning),
            unsafe_allow_html=True,
        )
        st.session_state.input_warning = None

    # Show welcome dashboard or active chat history
    if not st.session_state.messages and not st.session_state.pending_question:
        _render_welcome_screen(doc_meta, backend_ready=backend is not None)
    else:
        _render_chat_header(llm_label)
        for message in st.session_state.messages:
            _render_message(message, llm_label=llm_label)

    # Bottom chat input (supports Enter to submit + Send button)
    user_input = st.chat_input(
        "Ask about subjects, electives, or semesters...",
        disabled=backend is None,
    )

    if user_input is not None:
        if not user_input.strip():
            st.session_state.input_warning = (
                "Please enter a question about your syllabus before submitting."
            )
            st.rerun()
        else:
            _queue_question(user_input.strip())
            st.rerun()

    # Process a newly submitted question exactly once (pop before calling backend).
    pending = st.session_state.pending_question
    if pending:
        st.session_state.pending_question = None

        user_msg = {"role": "user", "content": pending}
        st.session_state.messages.append(user_msg)
        _render_message(user_msg, llm_label=llm_label)

        if backend is None:
            err = backend_error or {
                "title": "Backend unavailable",
                "message": "The local RAG backend is not initialized. Check the sidebar status.",
            }
            st.session_state.messages.append({"role": "assistant", "error": err})
            st.rerun()

        with st.chat_message("assistant", avatar="🎓"):
            st.markdown('<span class="cm-role-assistant"></span>', unsafe_allow_html=True)
            with st.spinner(f"Searching syllabus & generating answer with {llm_label}..."):
                started = time.perf_counter()
                result, query_error = query_rag_backend(
                    backend["ask_question"],
                    pending,
                    target_model=target_model,
                )
                elapsed = time.perf_counter() - started

        if query_error:
            st.session_state.messages.append({"role": "assistant", "error": query_error})
        elif result is not None:
            st.session_state.messages.append({
                "role": "assistant",
                "content": result.get("answer", ""),
                "sources": result.get("sources", []),
                "elapsed_s": elapsed,
            })

        st.rerun()


if __name__ == "__main__":
    main()
