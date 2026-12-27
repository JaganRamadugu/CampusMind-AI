"""Backend integration helpers for CampusMind AI.

Wraps the existing ``core.rag_pipeline`` module without modifying or
duplicating its RAG logic. Uses Streamlit caching so the embedding model,
ChromaDB connection, and extracted PDF pages are loaded only once.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Callable

import requests
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VECTOR_DB_DIR = PROJECT_ROOT / "vectorstore" / "chroma_db"
CHROMA_SQLITE_FILE = VECTOR_DB_DIR / "chroma.sqlite3"
PAGES_FILE = PROJECT_ROOT / "data" / "processed" / "pages.jsonl"
EXTRACTION_REPORT_FILE = PROJECT_ROOT / "data" / "processed" / "extraction_report.json"

DEFAULT_OLLAMA_BASE_URL = "http://localhost:11434"
DEFAULT_LLM_MODEL = "qwen3:1.7b"
DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_COLLECTION_NAME = "campusmind_documents"


def _ensure_project_root_on_path() -> None:
    root_str = str(PROJECT_ROOT)
    if root_str not in sys.path:
        sys.path.insert(0, root_str)


@st.cache_data(ttl=60, show_spinner=False)
def load_document_metadata() -> dict[str, Any]:
    """Load verified document facts from the project's extraction report."""
    metadata: dict[str, Any] = {
        "document_name": "aids_curriculum.pdf",
        "university": "JNTU Kakinada",
        "university_full": "Jawaharlal Nehru Technological University Kakinada",
        "course": "B.Tech Artificial Intelligence & Data Science",
        "regulation": "R23 Curriculum",
        "total_pages": 144,
        "extracted_pages": None,
        "total_characters": None,
        "report_loaded": False,
    }

    if EXTRACTION_REPORT_FILE.exists():
        try:
            with open(EXTRACTION_REPORT_FILE, "r", encoding="utf-8") as file:
                report = json.load(file)
            metadata["document_name"] = report.get("document", metadata["document_name"])
            metadata["total_pages"] = report.get("total_pages", metadata["total_pages"])
            metadata["extracted_pages"] = report.get("extracted_pages")
            metadata["total_characters"] = report.get("total_characters")
            metadata["report_loaded"] = True
        except (OSError, json.JSONDecodeError):
            pass

    return metadata


def check_backend_prerequisites() -> list[dict[str, str]]:
    """Verify local data artifacts required before importing rag_pipeline."""
    issues: list[dict[str, str]] = []

    if not VECTOR_DB_DIR.exists() or not CHROMA_SQLITE_FILE.exists():
        issues.append({
            "code": "chromadb_missing",
            "title": "Vector database not found",
            "message": (
                "ChromaDB storage is missing at `vectorstore/chroma_db/`. "
                "Please ensure the vector store exists or rebuild it with "
                "`python scripts/embed_store.py`."
            ),
        })

    if not PAGES_FILE.exists():
        issues.append({
            "code": "pages_missing",
            "title": "Extracted syllabus pages not found",
            "message": (
                "Processed pages file is missing at `data/processed/pages.jsonl`. "
                "Please ensure PDF extraction has completed."
            ),
        })

    return issues


@st.cache_resource(show_spinner=False)
def _import_rag_pipeline() -> dict[str, Any]:
    """Import core.rag_pipeline once per server process and expose its API."""
    _ensure_project_root_on_path()
    from core import rag_pipeline  # noqa: PLC0415

    ollama_url: str = getattr(rag_pipeline, "OLLAMA_URL", f"{DEFAULT_OLLAMA_BASE_URL}/api/chat")
    ollama_base = ollama_url.split("/api/")[0] if "/api/" in ollama_url else DEFAULT_OLLAMA_BASE_URL

    try:
        chunk_count = int(rag_pipeline.collection.count())
    except Exception:
        chunk_count = None

    return {
        "ask_question": rag_pipeline.ask_question,
        "llm_model": getattr(rag_pipeline, "LLM_MODEL", DEFAULT_LLM_MODEL),
        "embedding_model": getattr(rag_pipeline, "EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL),
        "collection_name": getattr(rag_pipeline, "COLLECTION_NAME", DEFAULT_COLLECTION_NAME),
        "ollama_url": ollama_url,
        "ollama_base_url": ollama_base,
        "top_k": getattr(rag_pipeline, "TOP_K", 5),
        "page_count": len(getattr(rag_pipeline, "PAGES", [])),
        "chunk_count": chunk_count,
    }


def load_rag_backend() -> tuple[dict[str, Any] | None, dict[str, str] | None]:
    """Safely load the cached RAG backend and return ``(backend, error)``."""
    prereq_issues = check_backend_prerequisites()
    if prereq_issues:
        return None, prereq_issues[0]

    try:
        backend = _import_rag_pipeline()
        return backend, None
    except Exception as exc:
        err_text = str(exc)
        if "collection" in err_text.lower() or "chroma" in err_text.lower():
            return None, {
                "code": "chromadb_error",
                "title": "ChromaDB could not be opened",
                "message": (
                    "The local ChromaDB collection could not be loaded. Verify that "
                    "`vectorstore/chroma_db/` contains the `campusmind_documents` collection."
                ),
            }
        return None, {
            "code": "backend_init_error",
            "title": "Backend initialization failed",
            "message": (
                "CampusMind AI could not initialize the local retrieval engine. "
                "Confirm the project virtual environment dependencies (`chromadb`, "
                "`sentence-transformers`, `requests`) are installed and retry."
            ),
        }


def _model_matches(installed_name: str, target_model: str) -> bool:
    inst = installed_name.strip().lower()
    target = target_model.strip().lower()
    if inst == target:
        return True
    if ":" not in target and inst == f"{target}:latest":
        return True
    return False


@st.cache_data(ttl=15, show_spinner=False)
def check_ollama_status(
    ollama_base_url: str = DEFAULT_OLLAMA_BASE_URL,
    target_model: str = DEFAULT_LLM_MODEL,
) -> dict[str, Any]:
    """Check whether Ollama is reachable and whether the target model is installed."""
    tags_url = f"{ollama_base_url.rstrip('/')}/api/tags"
    try:
        response = requests.get(tags_url, timeout=2.5)
        response.raise_for_status()
        payload = response.json()
        models = [m.get("name", "") for m in payload.get("models", []) if isinstance(m, dict)]
        has_target = any(_model_matches(name, target_model) for name in models)
        if has_target:
            return {
                "state": "online",
                "label": "Connected",
                "detail": f"Ollama is running and `{target_model}` is ready.",
                "models": models,
            }
        return {
            "state": "model_missing",
            "label": "Model Missing",
            "detail": (
                f"Ollama is running, but `{target_model}` is not installed. "
                f"Run `ollama pull {target_model}` in your terminal."
            ),
            "models": models,
        }
    except requests.ConnectionError:
        return {
            "state": "offline",
            "label": "Offline",
            "detail": (
                "Ollama is not reachable on localhost. Start Ollama with `ollama serve` "
                "to enable local answer generation."
            ),
            "models": [],
        }
    except requests.Timeout:
        return {
            "state": "offline",
            "label": "Timed Out",
            "detail": "Ollama did not respond in time. Verify the local service is running.",
            "models": [],
        }
    except (requests.RequestException, ValueError):
        return {
            "state": "offline",
            "label": "Unavailable",
            "detail": "Unable to verify Ollama status right now.",
            "models": [],
        }


def query_rag_backend(
    ask_fn: Callable[[str], dict[str, Any]],
    question: str,
    target_model: str = DEFAULT_LLM_MODEL,
) -> tuple[dict[str, Any] | None, dict[str, str] | None]:
    """Call ``core.rag_pipeline.ask_question`` with user-friendly error mapping."""
    cleaned = (question or "").strip()
    if not cleaned:
        return None, {
            "code": "empty_question",
            "title": "Please enter a question",
            "message": "Type a question about the AI & Data Science syllabus before sending.",
        }

    try:
        result = ask_fn(cleaned)
        if not isinstance(result, dict):
            return None, {
                "code": "invalid_response",
                "title": "Unexpected response format",
                "message": "The local RAG backend returned an unexpected result format.",
            }
        sources = result.get("sources")
        if not isinstance(sources, list):
            result["sources"] = []
        return result, None

    except ValueError:
        return None, {
            "code": "empty_question",
            "title": "Invalid question",
            "message": "Question cannot be empty. Please ask about a subject, elective, or semester.",
        }
    except requests.ConnectionError:
        return None, {
            "code": "ollama_offline",
            "title": "Ollama is not running",
            "message": (
                "Could not connect to the local Ollama server at `http://localhost:11434`. "
                "Start Ollama (for example, run `ollama serve` in PowerShell) and try again."
            ),
        }
    except requests.Timeout:
        return None, {
            "code": "ollama_timeout",
            "title": "Generation timed out",
            "message": (
                f"`{target_model}` took too long to generate a response. "
                "Check that Ollama is responsive and try a shorter or more specific question."
            ),
        }
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else None
        response_text = ""
        if exc.response is not None:
            try:
                response_text = exc.response.text.lower()
            except Exception:
                response_text = ""
        if status_code == 404 or "not found" in response_text:
            return None, {
                "code": "model_missing",
                "title": f"Model `{target_model}` is unavailable",
                "message": (
                    f"Ollama could not find `{target_model}`. "
                    f"Download it locally with `ollama pull {target_model}` and retry."
                ),
            }
        return None, {
            "code": "ollama_http_error",
            "title": "Local model request failed",
            "message": (
                "Ollama returned an error while generating the answer "
                f"(HTTP {status_code if status_code is not None else 'error'}). "
                "Verify that the local service is healthy and try again."
            ),
        }
    except requests.RequestException:
        return None, {
            "code": "request_error",
            "title": "Connection error",
            "message": (
                "A network error occurred while communicating with local Ollama. "
                "Ensure Ollama is running locally and retry."
            ),
        }
    except Exception:
        return None, {
            "code": "unexpected_error",
            "title": "Unable to generate answer",
            "message": (
                "An unexpected error occurred in the local RAG backend while processing "
                "your question. Please check the terminal logs and verify Ollama and ChromaDB "
                "are healthy."
            ),
        }


def short_embedding_name(model_id: str) -> str:
    """Display ``all-MiniLM-L6-v2`` cleanly instead of the full repo prefix."""
    return model_id.split("/")[-1] if "/" in model_id else model_id


def display_llm_name(model_tag: str) -> str:
    """Format Ollama model tag like ``qwen3:1.7b`` as ``Qwen3 1.7B``."""
    if model_tag.lower() == "qwen3:1.7b":
        return "Qwen3 1.7B"
    return model_tag.replace(":", " ").title()
