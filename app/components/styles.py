"""Theme-aware CSS and HTML component helpers for CampusMind AI."""

from __future__ import annotations

import html
from typing import Any

import streamlit as st


LIGHT_TOKENS = {
    "bg": "#F8FAFC",
    "surface": "#FFFFFF",
    "surface_alt": "#F1F5F9",
    "surface_hover": "#F8FAFC",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text": "#0F172A",
    "text_muted": "#475569",
    "text_subtle": "#64748B",
    "accent": "#2563EB",
    "accent_hover": "#1D4ED8",
    "accent_soft": "rgba(37, 99, 235, 0.08)",
    "accent_border": "rgba(37, 99, 235, 0.24)",
    "user_bg": "#EFF6FF",
    "user_border": "#BFDBFE",
    "user_text": "#0F172A",
    "assistant_bg": "#FFFFFF",
    "assistant_border": "#E2E8F0",
    "shadow_sm": "0 1px 2px rgba(15, 23, 42, 0.04)",
    "shadow_md": "0 4px 14px rgba(15, 23, 42, 0.06)",
    "kw_bg": "rgba(16, 185, 129, 0.10)",
    "kw_text": "#047857",
    "kw_border": "rgba(16, 185, 129, 0.24)",
    "sem_bg": "rgba(37, 99, 235, 0.09)",
    "sem_text": "#1D4ED8",
    "sem_border": "rgba(37, 99, 235, 0.22)",
    "ok_bg": "rgba(16, 185, 129, 0.11)",
    "ok_text": "#047857",
    "ok_dot": "#10B981",
    "warn_bg": "rgba(245, 158, 11, 0.12)",
    "warn_text": "#B45309",
    "warn_dot": "#F59E0B",
    "err_bg": "rgba(239, 68, 68, 0.09)",
    "err_text": "#B91C1C",
    "err_border": "rgba(239, 68, 68, 0.28)",
    "err_dot": "#EF4444",
    "excerpt_bg": "#F8FAFC",
    "code_bg": "#F1F5F9",
}

DARK_TOKENS = {
    "bg": "#0B1120",
    "surface": "#111827",
    "surface_alt": "#1A2332",
    "surface_hover": "#1E293B",
    "border": "#243044",
    "border_strong": "#334155",
    "text": "#F1F5F9",
    "text_muted": "#CBD5E1",
    "text_subtle": "#94A3B8",
    "accent": "#60A5FA",
    "accent_hover": "#93C5FD",
    "accent_soft": "rgba(96, 165, 250, 0.12)",
    "accent_border": "rgba(96, 165, 250, 0.28)",
    "user_bg": "#172554",
    "user_border": "rgba(96, 165, 250, 0.34)",
    "user_text": "#F8FAFC",
    "assistant_bg": "#111827",
    "assistant_border": "#243044",
    "shadow_sm": "0 1px 2px rgba(0, 0, 0, 0.28)",
    "shadow_md": "0 6px 20px rgba(0, 0, 0, 0.34)",
    "kw_bg": "rgba(16, 185, 129, 0.14)",
    "kw_text": "#6EE7B7",
    "kw_border": "rgba(16, 185, 129, 0.30)",
    "sem_bg": "rgba(96, 165, 250, 0.14)",
    "sem_text": "#93C5FD",
    "sem_border": "rgba(96, 165, 250, 0.30)",
    "ok_bg": "rgba(16, 185, 129, 0.14)",
    "ok_text": "#6EE7B7",
    "ok_dot": "#34D399",
    "warn_bg": "rgba(245, 158, 11, 0.14)",
    "warn_text": "#FCD34D",
    "warn_dot": "#FBBF24",
    "err_bg": "rgba(239, 68, 68, 0.14)",
    "err_text": "#FCA5A5",
    "err_border": "rgba(239, 68, 68, 0.34)",
    "err_dot": "#F87171",
    "excerpt_bg": "#0D1526",
    "code_bg": "#1E293B",
}


def get_theme_css(theme: str = "light") -> str:
    """Build complete CSS stylesheet for the selected theme (``light`` or ``dark``)."""
    t = DARK_TOKENS if theme == "dark" else LIGHT_TOKENS

    return f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {{
    --cm-bg: {t["bg"]};
    --cm-surface: {t["surface"]};
    --cm-surface-alt: {t["surface_alt"]};
    --cm-surface-hover: {t["surface_hover"]};
    --cm-border: {t["border"]};
    --cm-border-strong: {t["border_strong"]};
    --cm-text: {t["text"]};
    --cm-text-muted: {t["text_muted"]};
    --cm-text-subtle: {t["text_subtle"]};
    --cm-accent: {t["accent"]};
    --cm-accent-hover: {t["accent_hover"]};
    --cm-accent-soft: {t["accent_soft"]};
    --cm-accent-border: {t["accent_border"]};
    --cm-user-bg: {t["user_bg"]};
    --cm-user-border: {t["user_border"]};
    --cm-user-text: {t["user_text"]};
    --cm-assistant-bg: {t["assistant_bg"]};
    --cm-assistant-border: {t["assistant_border"]};
    --cm-shadow-sm: {t["shadow_sm"]};
    --cm-shadow-md: {t["shadow_md"]};
    --cm-kw-bg: {t["kw_bg"]};
    --cm-kw-text: {t["kw_text"]};
    --cm-kw-border: {t["kw_border"]};
    --cm-sem-bg: {t["sem_bg"]};
    --cm-sem-text: {t["sem_text"]};
    --cm-sem-border: {t["sem_border"]};
    --cm-ok-bg: {t["ok_bg"]};
    --cm-ok-text: {t["ok_text"]};
    --cm-ok-dot: {t["ok_dot"]};
    --cm-warn-bg: {t["warn_bg"]};
    --cm-warn-text: {t["warn_text"]};
    --cm-warn-dot: {t["warn_dot"]};
    --cm-err-bg: {t["err_bg"]};
    --cm-err-text: {t["err_text"]};
    --cm-err-border: {t["err_border"]};
    --cm-err-dot: {t["err_dot"]};
    --cm-excerpt-bg: {t["excerpt_bg"]};
    --cm-code-bg: {t["code_bg"]};
}}

/* Global app canvas & typography */
html, body, .stApp, [data-testid="stAppViewContainer"] {{
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background-color: var(--cm-bg) !important;
    color: var(--cm-text) !important;
}}

[data-testid="stHeader"] {{
    background-color: transparent !important;
    border-bottom: none !important;
}}

[data-testid="stToolbar"] button,
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"] button {{
    color: var(--cm-text-muted) !important;
}}

/* Main container width & spacing */
[data-testid="stMainBlockContainer"] {{
    max-width: 880px !important;
    padding-top: 1.75rem !important;
    padding-bottom: 6.5rem !important;
    padding-left: 1.5rem !important;
    padding-right: 1.5rem !important;
}}

/* Sidebar surface */
[data-testid="stSidebar"] {{
    background-color: var(--cm-surface) !important;
    border-right: 1px solid var(--cm-border) !important;
}}

[data-testid="stSidebar"] > div:first-child {{
    background-color: var(--cm-surface) !important;
}}

[data-testid="stSidebarContent"] {{
    padding-top: 1.25rem !important;
    padding-bottom: 1.25rem !important;
    color: var(--cm-text) !important;
}}

[data-testid="stSidebar"] hr {{
    border-color: var(--cm-border) !important;
    margin: 0.9rem 0 !important;
}}

/* Base text colors across markdown elements */
.stMarkdown, .stMarkdown p, .stMarkdown li, .stMarkdown h1, .stMarkdown h2,
.stMarkdown h3, .stMarkdown h4, .stMarkdown td, .stMarkdown th,
[data-testid="stCaptionContainer"], label {{
    color: var(--cm-text) !important;
}}

.stMarkdown code {{
    background-color: var(--cm-code-bg) !important;
    color: var(--cm-text) !important;
    border: 1px solid var(--cm-border) !important;
    border-radius: 6px !important;
    padding: 0.1rem 0.35rem !important;
    font-size: 0.84em !important;
}}

/* Hide subtle role marker spans */
.cm-role-user, .cm-role-assistant {{
    display: none !important;
}}

/* Sidebar brand block */
.cm-brand {{
    display: flex;
    align-items: center;
    gap: 0.72rem;
    padding: 0.15rem 0 0.85rem 0;
}}

.cm-brand-mark {{
    width: 38px;
    height: 38px;
    border-radius: 10px;
    background: var(--cm-accent-soft);
    border: 1px solid var(--cm-accent-border);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}}

.cm-brand-title {{
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--cm-text);
    line-height: 1.2;
}}

.cm-brand-sub {{
    font-size: 0.76rem;
    color: var(--cm-text-subtle);
    margin-top: 0.1rem;
    line-height: 1.25;
}}

/* Sidebar section label */
.cm-section-label {{
    font-size: 0.69rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--cm-text-subtle);
    margin: 0.9rem 0 0.45rem 0;
}}

/* Sidebar info card */
.cm-info-card {{
    background: var(--cm-surface-alt);
    border: 1px solid var(--cm-border);
    border-radius: 12px;
    padding: 0.78rem 0.88rem;
    margin-bottom: 0.65rem;
}}

.cm-kv-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
    padding: 0.3rem 0;
    font-size: 0.8rem;
    border-bottom: 1px solid var(--cm-border);
}}

.cm-kv-row:last-child {{
    border-bottom: none;
    padding-bottom: 0.05rem;
}}

.cm-kv-row:first-child {{
    padding-top: 0.05rem;
}}

.cm-kv-key {{
    color: var(--cm-text-subtle);
    font-weight: 500;
}}

.cm-kv-val {{
    color: var(--cm-text);
    font-weight: 600;
    text-align: right;
    word-break: break-word;
}}

/* Status pill */
.cm-status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.18rem 0.55rem;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    line-height: 1.2;
}}

.cm-status-dot {{
    width: 7px;
    height: 7px;
    border-radius: 50%;
    flex-shrink: 0;
}}

.cm-status-ok {{
    background: var(--cm-ok-bg);
    color: var(--cm-ok-text);
}}
.cm-status-ok .cm-status-dot {{ background: var(--cm-ok-dot); }}

.cm-status-warn {{
    background: var(--cm-warn-bg);
    color: var(--cm-warn-text);
}}
.cm-status-warn .cm-status-dot {{ background: var(--cm-warn-dot); }}

.cm-status-err {{
    background: var(--cm-err-bg);
    color: var(--cm-err-text);
}}
.cm-status-err .cm-status-dot {{ background: var(--cm-err-dot); }}

/* Document meta lines in sidebar */
.cm-doc-uni {{
    font-size: 0.82rem;
    font-weight: 600;
    color: var(--cm-text);
    line-height: 1.35;
}}

.cm-doc-course {{
    font-size: 0.76rem;
    color: var(--cm-text-muted);
    margin-top: 0.18rem;
    line-height: 1.35;
}}

.cm-doc-tags {{
    display: flex;
    flex-wrap: wrap;
    gap: 0.35rem;
    margin-top: 0.55rem;
}}

.cm-mini-tag {{
    font-size: 0.7rem;
    font-weight: 500;
    color: var(--cm-text-muted);
    background: var(--cm-surface);
    border: 1px solid var(--cm-border);
    border-radius: 6px;
    padding: 0.14rem 0.45rem;
}}

.cm-sidebar-footer {{
    font-size: 0.72rem;
    color: var(--cm-text-subtle);
    text-align: center;
    padding-top: 0.85rem;
    border-top: 1px solid var(--cm-border);
    margin-top: 0.9rem;
}}

/* Streamlit buttons */
.stButton > button {{
    background-color: var(--cm-surface) !important;
    color: var(--cm-text) !important;
    border: 1px solid var(--cm-border) !important;
    border-radius: 10px !important;
    font-weight: 500 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 0.85rem !important;
    box-shadow: var(--cm-shadow-sm) !important;
    transition: border-color 0.15s ease, background-color 0.15s ease, transform 0.12s ease !important;
}}

.stButton > button:hover {{
    border-color: var(--cm-accent-border) !important;
    background-color: var(--cm-surface-hover) !important;
    color: var(--cm-text) !important;
}}

.stButton > button:focus {{
    box-shadow: 0 0 0 2px var(--cm-accent-soft) !important;
    border-color: var(--cm-accent) !important;
}}

/* Primary buttons (New Chat) */
.stButton > button[kind="primary"] {{
    background-color: var(--cm-accent) !important;
    color: #FFFFFF !important;
    border-color: var(--cm-accent) !important;
}}

.stButton > button[kind="primary"]:hover {{
    background-color: var(--cm-accent-hover) !important;
    border-color: var(--cm-accent-hover) !important;
    color: #FFFFFF !important;
}}

/* Segmented control / radio for theme toggle */
[data-testid="stRadio"] > div {{
    gap: 0.4rem !important;
}}

[data-testid="stRadio"] label {{
    background: var(--cm-surface-alt) !important;
    border: 1px solid var(--cm-border) !important;
    border-radius: 8px !important;
    padding: 0.3rem 0.65rem !important;
    font-size: 0.78rem !important;
    color: var(--cm-text-muted) !important;
}}

/* Welcome hero */
.cm-hero {{
    text-align: center;
    padding: 2.2rem 1rem 1.8rem 1rem;
    max-width: 660px;
    margin: 0 auto;
}}

.cm-hero-badge {{
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    padding: 0.28rem 0.78rem;
    border-radius: 999px;
    background: var(--cm-accent-soft);
    border: 1px solid var(--cm-accent-border);
    color: var(--cm-accent);
    font-size: 0.74rem;
    font-weight: 600;
    margin-bottom: 1.05rem;
}}

.cm-hero h1 {{
    font-size: clamp(1.9rem, 4vw, 2.55rem) !important;
    font-weight: 700 !important;
    letter-spacing: -0.032em !important;
    line-height: 1.12 !important;
    margin: 0 0 0.75rem 0 !important;
    color: var(--cm-text) !important;
}}

.cm-hero p {{
    font-size: 1rem !important;
    line-height: 1.6 !important;
    color: var(--cm-text-muted) !important;
    margin: 0 auto !important;
    max-width: 540px;
}}

.cm-suggestions-label {{
    font-size: 0.73rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--cm-text-subtle);
    margin: 0.4rem 0 0.75rem 0;
    text-align: left;
}}

/* Suggestion cards (styled Streamlit buttons inside .cm-suggest-grid) */
.cm-suggest-card .stButton > button {{
    width: 100% !important;
    min-height: 78px !important;
    height: auto !important;
    text-align: left !important;
    justify-content: flex-start !important;
    align-items: flex-start !important;
    padding: 0.95rem 1.05rem !important;
    border-radius: 13px !important;
    background-color: var(--cm-surface) !important;
    border: 1px solid var(--cm-border) !important;
    box-shadow: var(--cm-shadow-sm) !important;
    white-space: normal !important;
    line-height: 1.45 !important;
}}

.cm-suggest-card .stButton > button p {{
    text-align: left !important;
    font-size: 0.87rem !important;
    font-weight: 500 !important;
    color: var(--cm-text) !important;
    margin: 0 !important;
    line-height: 1.45 !important;
}}

.cm-suggest-card .stButton > button:hover {{
    border-color: var(--cm-accent-border) !important;
    background-color: var(--cm-surface-hover) !important;
    box-shadow: var(--cm-shadow-md) !important;
    transform: translateY(-1px);
}}

/* Chat header strip when conversation is active */
.cm-chat-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding-bottom: 0.85rem;
    margin-bottom: 1.1rem;
    border-bottom: 1px solid var(--cm-border);
}}

.cm-chat-header-title {{
    font-size: 0.92rem;
    font-weight: 600;
    color: var(--cm-text);
}}

.cm-chat-header-meta {{
    font-size: 0.76rem;
    color: var(--cm-text-subtle);
}}

/* Chat message containers */
[data-testid="stChatMessage"] {{
    background-color: transparent !important;
    border: none !important;
    padding: 0.35rem 0 0.95rem 0 !important;
    gap: 0.75rem !important;
}}

/* Align student messages on the right */
[data-testid="stChatMessage"]:has(.cm-role-user) {{
    flex-direction: row-reverse !important;
    margin-left: auto !important;
    max-width: 82% !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-user) [data-testid="stChatMessageContent"] {{
    background-color: var(--cm-user-bg) !important;
    border: 1px solid var(--cm-user-border) !important;
    border-radius: 16px 4px 16px 16px !important;
    padding: 0.72rem 1rem !important;
    box-shadow: var(--cm-shadow-sm) !important;
    width: fit-content !important;
    max-width: 100% !important;
    margin-left: auto !important;
    flex: 0 1 auto !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-user) [data-testid="stChatMessageContent"] p {{
    color: var(--cm-user-text) !important;
    font-size: 0.92rem !important;
    line-height: 1.5 !important;
    margin-bottom: 0 !important;
}}

/* Align AI messages on the left with subtle card surface */
[data-testid="stChatMessage"]:has(.cm-role-assistant) {{
    max-width: 96% !important;
    margin-right: auto !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] {{
    background-color: var(--cm-assistant-bg) !important;
    border: 1px solid var(--cm-assistant-border) !important;
    border-radius: 4px 16px 16px 16px !important;
    padding: 0.95rem 1.15rem !important;
    box-shadow: var(--cm-shadow-sm) !important;
    min-width: 0 !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] p,
[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] li {{
    font-size: 0.92rem !important;
    line-height: 1.65 !important;
    color: var(--cm-text) !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] ul,
[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] ol {{
    padding-left: 1.35rem !important;
    margin-top: 0.35rem !important;
    margin-bottom: 0.65rem !important;
}}

[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] h1,
[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] h2,
[data-testid="stChatMessage"]:has(.cm-role-assistant) [data-testid="stChatMessageContent"] h3 {{
    font-size: 1rem !important;
    font-weight: 600 !important;
    margin-top: 0.8rem !important;
    margin-bottom: 0.35rem !important;
}}

[data-testid="stChatMessage"] [data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessage"] [data-testid="stChatMessageAvatarAssistant"],
[data-testid="stChatMessage"] [data-testid="stChatMessageAvatarCustom"] {{
    border-radius: 10px !important;
    border: 1px solid var(--cm-border) !important;
    background-color: var(--cm-surface) !important;
    color: var(--cm-accent) !important;
}}

/* Inline citation pills below assistant answer */
.cm-citation-strip {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.4rem;
    margin-top: 0.85rem;
    padding-top: 0.7rem;
    border-top: 1px solid var(--cm-border);
}}

.cm-citation-label {{
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--cm-text-subtle);
    margin-right: 0.15rem;
}}

.cm-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.28rem;
    font-size: 0.72rem;
    font-weight: 600;
    border-radius: 999px;
    padding: 0.17rem 0.56rem;
    line-height: 1.25;
}}

.cm-pill-keyword {{
    background: var(--cm-kw-bg);
    color: var(--cm-kw-text);
    border: 1px solid var(--cm-kw-border);
}}

.cm-pill-semantic {{
    background: var(--cm-sem-bg);
    color: var(--cm-sem-text);
    border: 1px solid var(--cm-sem-border);
}}

.cm-meta-note {{
    font-size: 0.71rem;
    color: var(--cm-text-subtle);
    margin-left: auto;
}}

/* Expanders (View Sources & Document Info) */
[data-testid="stExpander"] {{
    background-color: transparent !important;
    border: 1px solid var(--cm-border) !important;
    border-radius: 11px !important;
    margin-top: 0.65rem !important;
    overflow: hidden;
}}

[data-testid="stExpander"] details {{
    border: none !important;
    background-color: var(--cm-surface-alt) !important;
}}

[data-testid="stExpander"] summary {{
    background-color: var(--cm-surface-alt) !important;
    color: var(--cm-text-muted) !important;
    font-size: 0.81rem !important;
    font-weight: 600 !important;
    padding: 0.52rem 0.85rem !important;
}}

[data-testid="stExpander"] summary:hover {{
    color: var(--cm-text) !important;
}}

[data-testid="stExpanderDetails"] {{
    background-color: var(--cm-surface) !important;
    padding: 0.7rem 0.85rem 0.8rem 0.85rem !important;
    border-top: 1px solid var(--cm-border) !important;
}}

/* Source citation cards */
.cm-source-card {{
    background: var(--cm-surface-alt);
    border: 1px solid var(--cm-border);
    border-radius: 10px;
    padding: 0.78rem 0.9rem;
    margin-bottom: 0.6rem;
}}

.cm-source-card:last-child {{
    margin-bottom: 0;
}}

.cm-source-head {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.45rem;
    margin-bottom: 0.5rem;
}}

.cm-source-title {{
    font-size: 0.82rem;
    font-weight: 700;
    color: var(--cm-text);
}}

.cm-source-sub {{
    font-size: 0.72rem;
    color: var(--cm-text-subtle);
    font-weight: 500;
}}

.cm-source-excerpt {{
    background: var(--cm-excerpt-bg);
    border: 1px solid var(--cm-border);
    border-radius: 8px;
    padding: 0.62rem 0.75rem;
    font-size: 0.78rem;
    line-height: 1.55;
    color: var(--cm-text-muted);
    white-space: pre-wrap;
    max-height: 190px;
    overflow-y: auto;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}}

/* Error banner inside chat or top notice */
.cm-error-card {{
    background: var(--cm-err-bg);
    border: 1px solid var(--cm-err-border);
    border-radius: 11px;
    padding: 0.78rem 0.95rem;
    margin: 0.25rem 0;
}}

.cm-error-title {{
    font-size: 0.85rem;
    font-weight: 700;
    color: var(--cm-err-text);
    margin-bottom: 0.22rem;
}}

.cm-error-msg {{
    font-size: 0.82rem;
    line-height: 1.5;
    color: var(--cm-text-muted);
}}

.cm-empty-sources {{
    font-size: 0.8rem;
    color: var(--cm-text-subtle);
    padding: 0.4rem 0.1rem;
    font-style: italic;
}}

/* Bottom chat input bar */
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {{
    background: linear-gradient(to top, var(--cm-bg) 78%, transparent) !important;
    padding-top: 0.7rem !important;
    padding-bottom: 0.85rem !important;
}}

[data-testid="stChatInput"] {{
    max-width: 840px !important;
    margin: 0 auto !important;
    background-color: var(--cm-surface) !important;
    border: 1px solid var(--cm-border-strong) !important;
    border-radius: 14px !important;
    box-shadow: var(--cm-shadow-md) !important;
}}

[data-testid="stChatInput"]:focus-within {{
    border-color: var(--cm-accent) !important;
    box-shadow: 0 0 0 3px var(--cm-accent-soft), var(--cm-shadow-md) !important;
}}

[data-testid="stChatInput"] textarea {{
    color: var(--cm-text) !important;
    background-color: transparent !important;
    font-size: 0.92rem !important;
}}

[data-testid="stChatInput"] textarea::placeholder {{
    color: var(--cm-text-subtle) !important;
}}

[data-testid="stChatInputSubmitButton"],
[data-testid="stChatInput"] button {{
    background-color: var(--cm-accent) !important;
    color: #FFFFFF !important;
    border-radius: 10px !important;
    border: none !important;
}}

[data-testid="stChatInputSubmitButton"]:hover,
[data-testid="stChatInput"] button:hover {{
    background-color: var(--cm-accent-hover) !important;
}}

[data-testid="stChatInputSubmitButton"]:disabled,
[data-testid="stChatInput"] button:disabled {{
    background-color: var(--cm-surface-alt) !important;
    color: var(--cm-text-subtle) !important;
}}

/* Spinner text */
[data-testid="stSpinner"] p {{
    color: var(--cm-text-muted) !important;
    font-size: 0.86rem !important;
}}

/* Hide Streamlit footer clutter subtly */
footer {{
    visibility: hidden;
}}

/* Responsive adjustments */
@media (max-width: 768px) {{
    [data-testid="stMainBlockContainer"] {{
        padding-top: 1.1rem !important;
        padding-left: 0.9rem !important;
        padding-right: 0.9rem !important;
        padding-bottom: 5.5rem !important;
    }}

    [data-testid="stChatMessage"]:has(.cm-role-user) {{
        max-width: 94% !important;
    }}

    [data-testid="stChatMessage"]:has(.cm-role-assistant) {{
        max-width: 100% !important;
    }}

    .cm-hero {{
        padding: 1.35rem 0.25rem 1.2rem 0.25rem;
    }}

    .cm-suggest-card .stButton > button {{
        min-height: 62px !important;
    }}

    .cm-meta-note {{
        margin-left: 0;
        width: 100%;
    }}
}}
</style>
"""


def inject_theme(theme: str = "light") -> None:
    """Inject the active theme stylesheet into the Streamlit page."""
    st.markdown(get_theme_css(theme), unsafe_allow_html=True)


def brand_logo_svg(theme: str = "light") -> str:
    """Minimal geometric academic-AI emblem for CampusMind AI."""
    stroke = "#60A5FA" if theme == "dark" else "#2563EB"
    return (
        f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" '
        f'xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        f'<path d="M12 3L2 8.2L12 13.4L22 8.2L12 3Z" stroke="{stroke}" '
        f'stroke-width="1.9" stroke-linejoin="round"/>'
        f'<path d="M5.5 10.6V16.1C5.5 16.1 8.4 18.8 12 18.8C15.6 18.8 18.5 16.1 18.5 16.1V10.6" '
        f'stroke="{stroke}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<circle cx="20.5" cy="14" r="1.4" fill="{stroke}"/>'
        f'<path d="M20.5 9.2V12.6" stroke="{stroke}" stroke-width="1.6" stroke-linecap="round"/>'
        f'</svg>'
    )


def render_status_pill(state: str, label: str) -> str:
    """Render a compact colored status indicator pill."""
    cls = {
        "online": "cm-status-ok",
        "ready": "cm-status-ok",
        "model_missing": "cm-status-warn",
        "offline": "cm-status-err",
        "error": "cm-status-err",
    }.get(state, "cm-status-warn")
    safe_label = html.escape(label)
    return (
        f'<span class="cm-status-pill {cls}">'
        f'<span class="cm-status-dot"></span>{safe_label}</span>'
    )


def render_citation_pills(sources: list[dict[str, Any]], elapsed_s: float | None = None, model_label: str = "Qwen3 1.7B") -> str:
    """Build inline citation badges summarizing retrieved PDF pages."""
    meta_html = ""
    if elapsed_s is not None:
        meta_html = (
            f'<span class="cm-meta-note">{html.escape(model_label)} · {elapsed_s:.1f}s</span>'
        )

    if not sources:
        if not meta_html:
            return ""
        return (
            '<div class="cm-citation-strip">'
            '<span class="cm-citation-label">No supporting PDF sources retrieved</span>'
            + meta_html
            + "</div>"
        )

    pills: list[str] = []
    for src in sources:
        page_num = src.get("page_number", "?")
        src_type = str(src.get("source_type", "semantic")).lower()
        is_keyword = src_type == "keyword"
        pill_cls = "cm-pill-keyword" if is_keyword else "cm-pill-semantic"
        type_label = "Keyword" if is_keyword else "Semantic"
        pills.append(
            f'<span class="cm-pill {pill_cls}">p.{html.escape(str(page_num))} · {type_label}</span>'
        )

    return (
        '<div class="cm-citation-strip">'
        '<span class="cm-citation-label">Sources</span>'
        + "".join(pills)
        + meta_html
        + "</div>"
    )


def render_source_card(source: dict[str, Any]) -> str:
    """Build a single escaped source citation card for the View Sources expander."""
    page_num = html.escape(str(source.get("page_number", "Unknown")))
    src_type_raw = str(source.get("source_type", "unknown")).lower()
    is_keyword = src_type_raw == "keyword"
    pill_cls = "cm-pill-keyword" if is_keyword else "cm-pill-semantic"
    src_label = (
        "Keyword Match" if is_keyword
        else ("Semantic Search" if src_type_raw == "semantic" else src_type_raw.title())
    )

    chunk_id = str(source.get("chunk_id", "")).strip()
    if chunk_id == "full_page":
        chunk_label = "Full PDF Page"
    elif chunk_id:
        chunk_label = chunk_id
    else:
        chunk_label = "Excerpt"

    distance = source.get("distance")
    sub_parts = [chunk_label]
    if isinstance(distance, (int, float)):
        sub_parts.append(f"Distance: {distance:.3f}")
    sub_text = html.escape(" · ".join(sub_parts))

    raw_text = str(source.get("text", "")).strip()
    if not raw_text:
        excerpt_html = '<div class="cm-source-excerpt"><em>Excerpt unavailable.</em></div>'
    else:
        excerpt_html = f'<div class="cm-source-excerpt">{html.escape(raw_text)}</div>'

    return (
        '<div class="cm-source-card">'
        '<div class="cm-source-head">'
        f'<div><span class="cm-source-title">PDF Page {page_num}</span> '
        f'<span class="cm-source-sub">· {sub_text}</span></div>'
        f'<span class="cm-pill {pill_cls}">{html.escape(src_label)}</span>'
        '</div>'
        f'{excerpt_html}'
        '</div>'
    )


def render_error_card(title: str, message: str) -> str:
    """Render a clean inline error card with safe HTML escaping."""
    # Allow inline backticks to render as subtle <code> spans safely
    safe_title = html.escape(title)
    parts = message.split("`")
    rendered_parts = []
    for i, part in enumerate(parts):
        escaped = html.escape(part)
        if i % 2 == 1:
            rendered_parts.append(f"<code>{escaped}</code>")
        else:
            rendered_parts.append(escaped)
    safe_msg = "".join(rendered_parts)
    return (
        '<div class="cm-error-card">'
        f'<div class="cm-error-title">{safe_title}</div>'
        f'<div class="cm-error-msg">{safe_msg}</div>'
        '</div>'
    )
