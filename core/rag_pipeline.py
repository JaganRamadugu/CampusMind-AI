
import json
import math
import re
from collections import Counter
from pathlib import Path

import chromadb
import requests
from sentence_transformers import SentenceTransformer

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

ROOT_DIR = Path(__file__).resolve().parents[1]

VECTOR_DB_DIR = ROOT_DIR / "vectorstore" / "chroma_db"
PAGES_FILE = ROOT_DIR / "data" / "processed" / "pages.jsonl"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_URL = "http://localhost:11434/api/chat"
LLM_MODEL = "qwen3:1.7b"

COLLECTION_NAME = "campusmind_documents"
TOP_K = 5

STOP_WORDS = {
    "which", "what", "who", "whom", "whose", "where", "when", "why", "how",
    "are", "is", "was", "were", "be", "been", "being",
    "the", "a", "an", "and", "or", "in", "on", "at", "of", "for", "to",
    "by", "with", "from", "into", "under", "between", "about", "after",
    "does", "do", "did", "can", "could", "will", "would", "shall", "should",
    "have", "has", "had", "may", "might",
    "this", "that", "these", "those", "its", "their", "your", "our", "it",
    "many", "much", "only", "also", "both", "each", "all", "any", "some",
    "include", "included", "includes", "including",
    "subject", "subjects", "curriculum", "syllabus",
    "explain", "tell", "me", "offered", "offer",
    "listed", "list", "used", "use", "using", "mentioned", "specified",
    "covered", "cover", "taught", "allocated", "carry", "carries",
    "following", "follows", "follow", "give", "show", "describe",
}

ORDINAL_TO_ROMAN = {
    "first": "i",
    "1st": "i",
    "second": "ii",
    "2nd": "ii",
    "third": "iii",
    "3rd": "iii",
    "fourth": "iv",
    "4th": "iv",
    "fifth": "v",
    "5th": "v",
}

# Short acronyms / Roman numerals / tokens that must never be singularized.
PROTECTED_TOKENS = {
    "ai", "ds", "ml", "dl", "os", "db", "cs", "es", "hc", "mc", "bs", "ns",
    "i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x",
    "is", "as", "us", "vs", "its", "his", "yes", "bus", "gas", "has", "was",
    "his", "bos", "iot", "nlp", "sql", "xml", "css", "aws", "cnn", "rnn",
    "gan", "vae", "llm", "rag", "api", "gui", "cpu", "gpu", "lru", "dfs", "bfs",
}

# Regex patterns for general academic syllabus headings.
YEAR_SEM_PATTERN = re.compile(r"\b(i|ii|iii|iv)\s+year\s+(i|ii)\s+semester\b")
YEAR_ONLY_PATTERN = re.compile(r"\b(i|ii|iii|iv)\s+year\b")
ELECTIVE_PATTERN = re.compile(r"\b(professional|open)\s+elective\s+(i|ii|iii|iv|v)\b")

# Course-structure row / header cues.
STRUCTURE_TABLE_MARKERS = re.compile(
    r"s\.?\s*no\.?\s+category\s+title\s+l\s+t\s+p\s+(?:credits|c\b)",
    re.IGNORECASE,
)
COURSE_CREDIT_HEADER_RE = re.compile(
    r"\bL\s*\n\s*T\s*\n\s*P\s*\n\s*(?:Credits|C\b)\s*\n\s*([\d-]+)\s*\n\s*([\d-]+)\s*\n\s*([\d-]+)\s*\n\s*([\d.-]+)",
    re.IGNORECASE,
)
TABLE_QUERY_CUES = {
    "credit", "credits", "category", "structure", "semester",
    "elective", "mooc", "internship", "audit", "core",
}
OBJECTIVE_QUERY_CUES = {
    "objective", "objectives", "outcome", "outcomes", "unit", "units",
    "topic", "topics", "experiment", "experiments", "package", "packages",
    "software", "dataset", "datasets", "algorithm", "algorithms",
    "method", "methods", "technique", "techniques", "operation", "operations",
    "framework", "frameworks", "model", "models", "prerequisite", "prerequisites",
    "schema", "schemas", "preprocessing", "normal", "form", "forms",
}


# --------------------------------------------------
# LOAD MODELS AND DATABASE
# --------------------------------------------------

print("Loading embedding model...")
embedding_model = SentenceTransformer(
    EMBEDDING_MODEL,
    device="cpu"
)

print("Connecting to ChromaDB...")
client = chromadb.PersistentClient(path=str(VECTOR_DB_DIR))
collection = client.get_collection(name=COLLECTION_NAME)

print("Loading extracted PDF pages...")

PAGES = []

with open(PAGES_FILE, "r", encoding="utf-8") as file:
    for line in file:
        PAGES.append(json.loads(line))

print(f"Loaded {len(PAGES)} PDF pages.")


# --------------------------------------------------
# TEXT NORMALIZATION & INDEXING
# --------------------------------------------------


def _replace_ordinals(text: str) -> str:
    """Convert ordinal year/semester phrases (e.g. 'third year') to Roman numerals."""

    def _sub(match: re.Match) -> str:
        ordinal = match.group(1)
        noun = match.group(2)
        return f"{ORDINAL_TO_ROMAN.get(ordinal, ordinal)} {noun}"

    return re.sub(
        r"\b(first|1st|second|2nd|third|3rd|fourth|4th|fifth|5th)\s+(year|semester)\b",
        _sub,
        text,
    )


def _canonical_token(token: str) -> str:
    """Lightly fold regular English plurals without corrupting acronyms/numerals."""
    if len(token) <= 4 or token in PROTECTED_TOKENS or token.isdigit():
        return token
    if token.endswith("ies") and len(token) > 5:
        return token[:-3] + "y"
    if token.endswith("sses") or token.endswith("ches") or token.endswith("shes") or token.endswith("xes"):
        return token[:-2]
    if token.endswith("s") and not token.endswith("ss") and not token.endswith("us") and not token.endswith("is"):
        return token[:-1]
    return token


def normalize_text(text: str) -> str:
    """Normalize text, including abbreviations (A.I.) and ordinal year/semester terms."""

    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)

    # Convert "a i" into "ai" so A.I. and AI match.
    text = re.sub(r"\ba\s+i\b", "ai", text)

    # Convert "b tech" consistently; normalize ordinals before year/semester.
    text = _replace_ordinals(text)

    # Remove common suffix artifacts like "iind" -> "ii" / "iiird" -> "iii".
    text = re.sub(r"\b(i{1,3}|iv)(?:st|nd|rd|th)\b", r"\1", text)

    # Fold hyphen-split single-letter "a i" occurrences after punctuation cleanup.
    return re.sub(r"\s+", " ", text).strip()


def _tokenize_canonical(normalized_text: str, drop_stopwords: bool = True) -> list[str]:
    tokens = normalized_text.split()
    out = []
    for tok in tokens:
        if drop_stopwords and tok in STOP_WORDS:
            continue
        canon = _canonical_token(tok)
        if drop_stopwords and canon in STOP_WORDS:
            continue
        out.append(canon)
    return out


def _extract_ngrams(tokens: list[str], n: int) -> set[str]:
    if len(tokens) < n:
        return set()
    return {" ".join(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _build_lexical_index(pages: list[dict]) -> dict:
    """Build an in-memory IDF index over all extracted PDF pages."""
    doc_freq: Counter = Counter()
    phrase_df: Counter = Counter()
    entries = []

    for page in pages:
        raw_text = page.get("text", "")
        norm = normalize_text(raw_text)
        raw_tokens = norm.split()
        canon_tokens = [_canonical_token(t) for t in raw_tokens]
        token_set = set(canon_tokens)
        token_counts = Counter(canon_tokens)

        bigrams = _extract_ngrams(raw_tokens, 2)
        trigrams = _extract_ngrams(raw_tokens, 3)

        for tok in token_set:
            doc_freq[tok] += 1
        for ph in bigrams | trigrams:
            phrase_df[ph] += 1

        is_structure_page = bool(STRUCTURE_TABLE_MARKERS.search(raw_text))
        is_overview_table = is_structure_page or ("s no" in norm and "category" in norm and "credits" in norm)

        entries.append({
            "page_number": page["page_number"],
            "text": raw_text,
            "norm": norm,
            "token_set": token_set,
            "token_counts": token_counts,
            "bigrams": bigrams,
            "trigrams": trigrams,
            "is_structure_page": is_overview_table,
            "headings_year_sem": set(YEAR_SEM_PATTERN.findall(norm)),
            "headings_elective": set(ELECTIVE_PATTERN.findall(norm)),
        })

    num_docs = max(len(pages), 1)
    idf = {
        tok: math.log((num_docs + 1.0) / (df + 1.0)) + 1.0
        for tok, df in doc_freq.items()
    }
    default_idf = math.log((num_docs + 1.0) / 1.0) + 1.0

    # Also store page lookup map for fast access.
    by_page = {e["page_number"]: e for e in entries}

    return {
        "entries": entries,
        "by_page": by_page,
        "idf": idf,
        "default_idf": default_idf,
        "phrase_df": phrase_df,
        "num_docs": num_docs,
    }


LEXICAL_INDEX = _build_lexical_index(PAGES)
print("RAG components initialized!")


# --------------------------------------------------
# KEYWORD & STRUCTURAL PAGE SEARCH
# --------------------------------------------------


def _term_idf(term: str) -> float:
    return LEXICAL_INDEX["idf"].get(term, LEXICAL_INDEX["default_idf"])


def _phrase_weight(phrase: str) -> float:
    """Reward rare multi-word phrases present in both query and page."""
    df = LEXICAL_INDEX["phrase_df"].get(phrase, 0)
    if df == 0:
        return 0.0
    # Skip boilerplate phrases appearing across too many pages.
    max_df = max(12, int(LEXICAL_INDEX["num_docs"] * 0.18))
    if df > max_df:
        return 0.0
    # Rarer phrases receive stronger boost.
    return math.log((LEXICAL_INDEX["num_docs"] + 1.0) / (df + 1.0)) / math.log(LEXICAL_INDEX["num_docs"] + 1.0)


def _extract_structural_targets(normalized_question: str) -> list[dict]:
    """Identify explicit syllabus structural targets mentioned in a question."""
    targets: list[dict] = []
    seen = set()

    for year_rom, sem_rom in YEAR_SEM_PATTERN.findall(normalized_question):
        key = ("year_sem", year_rom, sem_rom)
        if key not in seen:
            seen.add(key)
            targets.append({
                "kind": "year_sem",
                "phrase": f"{year_rom} year {sem_rom} semester",
                "tuple": (year_rom, sem_rom),
            })

    for kind, num in ELECTIVE_PATTERN.findall(normalized_question):
        key = ("elective", kind, num)
        if key not in seen:
            seen.add(key)
            targets.append({
                "kind": "elective",
                "phrase": f"{kind} elective {num}",
                "tuple": (kind, num),
            })

    return targets


def _split_query_subclauses(question: str) -> list[str]:
    """Split compound questions on coordinating conjunctions when informative."""
    # Keep original punctuation boundaries light: split on " and " or ";" / ","
    raw_parts = re.split(r"\b(?:and|as well as)\b|;", question, flags=re.IGNORECASE)
    parts: list[str] = []
    for part in raw_parts:
        cleaned = part.strip(" ,?.:")
        if not cleaned:
            continue
        norm_part = normalize_text(cleaned)
        terms = _tokenize_canonical(norm_part, drop_stopwords=True)
        if len(terms) >= 2:
            parts.append(cleaned)
    return parts if len(parts) >= 2 else []


def _extract_distinct_phrases(normalized_text: str) -> list[str]:
    """Extract informative rare bigrams and trigrams from a normalized query."""
    tokens = normalized_text.split()
    candidates: list[str] = []
    seen = set()

    for n in (3, 2):
        for i in range(len(tokens) - n + 1):
            slice_tokens = tokens[i:i + n]
            # Avoid phrases consisting solely of stop words.
            if all(t in STOP_WORDS for t in slice_tokens):
                continue
            # Avoid phrases starting/ending with weak filler words when bigram.
            if n == 2 and (slice_tokens[0] in STOP_WORDS or slice_tokens[1] in STOP_WORDS):
                continue
            phrase = " ".join(slice_tokens)
            if phrase not in seen and _phrase_weight(phrase) > 0:
                seen.add(phrase)
                candidates.append(phrase)

    return candidates


def _score_pages_idf(
    query_text: str,
    prefer_structure: bool = False,
) -> tuple[list[dict], list[str]]:
    """Score all pages using IDF-weighted term coverage and rare-phrase matching."""
    norm_query = normalize_text(query_text)
    query_terms = list(dict.fromkeys(_tokenize_canonical(norm_query, drop_stopwords=True)))

    if not query_terms:
        return [], []

    total_idf = sum(_term_idf(t) for t in query_terms)
    rare_phrases = _extract_distinct_phrases(norm_query)
    raw_query_targets = _extract_structural_targets(norm_query)

    results = []

    for entry in LEXICAL_INDEX["entries"]:
        matched_terms = [t for t in query_terms if t in entry["token_set"]]
        if not matched_terms:
            continue

        matched_idf = sum(_term_idf(t) for t in matched_terms)
        idf_coverage = matched_idf / total_idf if total_idf > 0 else 0.0

        # Phrase match bonus (scaled by phrase rarity across the PDF).
        phrase_bonus = 0.0
        matched_phrases = []
        for ph in rare_phrases:
            if ph in entry["norm"]:
                w = _phrase_weight(ph)
                phrase_bonus += 0.22 * w
                matched_phrases.append(ph)
        phrase_bonus = min(phrase_bonus, 0.55)

        # Structural heading match bonus (generic for any Year/Semester or Elective).
        target_bonus = 0.0
        for target in raw_query_targets:
            if target["kind"] == "year_sem" and target["tuple"] in entry["headings_year_sem"]:
                target_bonus += 0.20
                if prefer_structure and entry["is_structure_page"]:
                    target_bonus += 0.22
            elif target["kind"] == "elective" and target["tuple"] in entry["headings_elective"]:
                target_bonus += 0.24
                if entry["is_structure_page"]:
                    target_bonus += 0.20

        # Light preference for overview/table pages when query asks for credits/category;
        # conversely, when matching syllabus-detail sub-clauses, prefer actual syllabus
        # pages over overview tables that only list course titles.
        if prefer_structure and entry["is_structure_page"] and idf_coverage >= 0.35:
            structure_bonus = 0.10
        elif (not prefer_structure) and entry["is_structure_page"]:
            structure_bonus = -0.15
        else:
            structure_bonus = 0.0

        score = idf_coverage + phrase_bonus + target_bonus + structure_bonus

        if score > 0:
            results.append({
                "page_number": entry["page_number"],
                "text": entry["text"],
                "score": score,
                "idf_coverage": idf_coverage,
                "matched_terms": set(matched_terms),
                "matched_phrases": matched_phrases,
                "is_structure_page": entry["is_structure_page"],
            })

    results.sort(
        key=lambda item: (item["score"], item["idf_coverage"]),
        reverse=True,
    )
    return results, query_terms


def _keyword_search_detailed(question: str, top_n: int = 8) -> tuple[list[dict], list[str]]:
    """Internal detailed IDF-weighted keyword search returning scores and matched terms."""
    norm_q = normalize_text(question)
    raw_terms = set(_tokenize_canonical(norm_q, drop_stopwords=True))
    prefer_structure = bool(raw_terms & TABLE_QUERY_CUES)
    results, query_terms = _score_pages_idf(question, prefer_structure=prefer_structure)
    return results[:top_n], query_terms


def keyword_search(question: str):
    """Rank pages using IDF-weighted keyword and rare-phrase matching."""
    detailed, _ = _keyword_search_detailed(question, top_n=5)
    return [
        {
            "page_number": item["page_number"],
            "text": item["text"],
            "score": round(item["score"], 6),
        }
        for item in detailed
    ]


# --------------------------------------------------
# SEMANTIC SEARCH
# --------------------------------------------------


def semantic_search(question: str):
    """Retrieve semantically similar chunks from ChromaDB."""

    query_embedding = embedding_model.encode(
        question,
        normalize_embeddings=True
    )

    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(TOP_K, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    chunks = []

    if not results["documents"] or not results["documents"][0]:
        return chunks

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        chunks.append({
            "page_number": metadata["page_number"],
            "chunk_id": metadata["chunk_id"],
            "text": document,
            "distance": distance
        })

    return chunks


# --------------------------------------------------
# MULTI-PAGE HYBRID RETRIEVAL
# --------------------------------------------------


def _best_page_for_target(target: dict, query_terms: list[str], prefer_structure: bool) -> dict | None:
    """Find the single best PDF page matching a specific structural heading."""
    t_kind = target["kind"]
    t_tuple = target["tuple"]
    t_set = set(query_terms)

    best_entry = None
    best_rank = None

    for entry in LEXICAL_INDEX["entries"]:
        if t_kind == "year_sem":
            if t_tuple not in entry["headings_year_sem"]:
                continue
        elif t_kind == "elective":
            if t_tuple not in entry["headings_elective"]:
                continue
        else:
            continue

        # Prefer structure-table pages for credit/category/elective queries.
        is_struct = 1 if entry["is_structure_page"] else 0
        # Exact heading appears in the top portion of a structure page.
        norm_head = entry["norm"][:260]
        head_match = 1 if target["phrase"] in norm_head else 0
        # Tie-break by IDF overlap with the rest of the question.
        overlap_idf = sum(_term_idf(t) for t in (t_set & entry["token_set"]))
        # For elective listings, prefer pages that actually list multiple items or are tables.
        rank = (
            is_struct if (prefer_structure or t_kind == "elective") else 0,
            head_match,
            overlap_idf,
            -entry["page_number"],
        )
        if best_rank is None or rank > best_rank:
            best_rank = rank
            best_entry = entry

    if best_entry is None:
        return None

    return {
        "page_number": best_entry["page_number"],
        "chunk_id": "full_page",
        "text": best_entry["text"],
        "source_type": "keyword",
    }


def _should_keep_single_page(top_item: dict, runner_up: dict | None) -> bool:
    """Check whether one exact page clearly dominates and satisfies the query."""
    if top_item["idf_coverage"] < 0.72:
        return False
    if runner_up is None:
        return True
    return (top_item["score"] - runner_up["score"]) >= 0.30


def _format_course_table_rows(text: str) -> str:
    """Annotate PyMuPDF-flattened course-structure tables for clearer LLM reading.

    Leaves non-matching text completely untouched. Only operates on the LLM
    context string — never mutates stored source excerpts.
    """
    # Step 1: Collapse individual course L/T/P/C vertical headers into one clear line.
    text = COURSE_CREDIT_HEADER_RE.sub(
        lambda m: f"L={m.group(1)}, T={m.group(2)}, P={m.group(3)}, Credits={m.group(4)}",
        text,
    )

    # Step 2: Reconstruct multi-row course-structure tables where PyMuPDF splits
    # each cell onto separate lines: <S.No.> <Category> <Title> <L> <T> <P> <Credits>.
    header_match = STRUCTURE_TABLE_MARKERS.search(text)
    if not header_match:
        return text

    prefix = text[:header_match.end()]
    body = text[header_match.end():]

    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    if not lines:
        return text

    # Collect tokens for each numbered row starting with an integer S.No. (1..15)
    # and ending with 4 numeric/dash values (L, T, P, Credits).
    num_or_dash = re.compile(r"^(?:\d+(?:\.\d+)?|-)$")
    row_start = re.compile(r"^(\d{1,2})\b(.*)$")

    reconstructed: list[str] = []
    i = 0
    found_any_row = False
    after_total = False

    while i < len(lines):
        if after_total:
            reconstructed.append(lines[i])
            i += 1
            continue

        m = row_start.match(lines[i])
        if m and 1 <= int(m.group(1)) <= 15 and lines[i].isdigit():
            serial = m.group(1)
            j = i + 1
            row_lines: list[str] = []
            while j < len(lines):
                # Stop at footer markers or next numbered row once we already saw 4 trailing numbers.
                low = lines[j].lower()
                if low.startswith("total") or low.startswith("note:") or low.startswith("mandatory ") or low.startswith("*mandatory") or low.startswith("mc ") or low.startswith("hc "):
                    break
                if lines[j].isdigit() and 1 <= int(lines[j]) <= 15 and len(row_lines) >= 5 and all(num_or_dash.match(x) for x in row_lines[-4:]):
                    break
                row_lines.append(lines[j])
                j += 1

            # Check if the row ends cleanly with 4 L/T/P/Credits values.
            if len(row_lines) >= 5 and all(num_or_dash.match(x) for x in row_lines[-4:]):
                l_val, t_val, p_val, c_val = row_lines[-4:]
                desc = " ".join(row_lines[:-4])
                reconstructed.append(
                    f"[Row {serial}] {desc} | L={l_val}, T={t_val}, P={p_val}, Credits={c_val}"
                )
                found_any_row = True
                i = j
                continue

        # Format standalone Total row if it ends with 4 numeric values.
        if lines[i].lower() == "total" and i + 4 < len(lines) and all(num_or_dash.match(lines[i + k]) for k in range(1, 5)):
            reconstructed.append(
                f"[Total] L={lines[i + 1]}, T={lines[i + 2]}, P={lines[i + 3]}, Total Credits={lines[i + 4]}"
            )
            after_total = True
            i += 5
            continue

        reconstructed.append(lines[i])
        i += 1

    if not found_any_row:
        return text

    return prefix + "\n" + "\n".join(reconstructed)


def _extract_page_banner(text: str) -> str:
    """Extract a concise grounded header (year/semester, course title, L/T/P/C).

    PyMuPDF extracts many course titles and credit blocks at the *bottom* of
    syllabus pages. Hoisting them into the ``[PDF Page N | ...]`` banner lets
    small local LLMs clearly associate each page's content with its exact
    course, lab, semester, and credit structure.
    """
    formatted = _format_course_table_rows(text)
    lines = [ln.strip() for ln in formatted.splitlines() if ln.strip()]
    if not lines:
        return ""

    # 1. Check trailing bottom-anchored syllabus banner (III & IV Year pages).
    sem_banner_re = re.compile(
        r"^(?:(?:I|II|III|IV)\s+B\.?\s*Tech\.?\s*[–-]?\s*(?:I|II)\s+Semester|"
        r"B\.?\s*Tech\.?\s*[–-]?\s*(?:I|II|III|IV)\s+Year\s+(?:I|II)\s+Semester|"
        r"(?:I|II|III|IV)\s+Year\s+(?:I|II)\s+Semester)\b",
        re.IGNORECASE,
    )
    credit_line_re = re.compile(r"^L=[\d-]+,\s*T=[\d-]+,\s*P=[\d-]+,\s*Credits=[\d.-]+$")

    tail_start = max(0, len(lines) - 10)
    for idx in range(len(lines) - 1, tail_start - 1, -1):
        if sem_banner_re.match(lines[idx]):
            sem_line = re.sub(r"\s+", " ", lines[idx])
            title_parts: list[str] = []
            credits_line = ""
            for nxt in lines[idx + 1:]:
                if credit_line_re.match(nxt):
                    credits_line = nxt
                    break
                if len(nxt) <= 60:
                    title_parts.append(re.sub(r"\s+", " ", nxt))
                if len(title_parts) >= 4:
                    break
            parts = [sem_line]
            if title_parts:
                parts.append(" ".join(title_parts))
            if credits_line:
                parts.append(credits_line)
            return " | ".join(parts)

    # 2. Check top-anchored header (course-structure tables & II Year syllabus pages).
    head_end = min(len(lines), 12)
    sem_idx = None
    for idx in range(head_end):
        if sem_banner_re.match(lines[idx]):
            sem_idx = idx
            break

    if sem_idx is not None:
        parts = [re.sub(r"\s+", " ", lines[sem_idx])]
        # For structure tables, label explicitly so the LLM distinguishes overview tables.
        if STRUCTURE_TABLE_MARKERS.search(text):
            parts.append("Course Structure Table")
        else:
            title_parts = []
            for nxt in lines[sem_idx + 1:min(len(lines), sem_idx + 4)]:
                if any(k in nxt.lower() for k in ("course objective", "pre-requisite", "unit", "outcome")):
                    break
                if len(nxt) <= 70:
                    title_parts.append(re.sub(r"\s+", " ", nxt))
            if title_parts:
                parts.append(" ".join(title_parts))
        return " | ".join(parts)

    return ""


def _format_page_for_context(text: str) -> str:
    """Apply safe, generic table-readability cleanup before passing context to the LLM."""
    return _format_course_table_rows(text)


def _format_context_block(source: dict) -> str:
    """Format one retrieved source page with its grounded banner header."""
    page_num = source["page_number"]
    body = _format_page_for_context(source["text"])
    banner = _extract_page_banner(source["text"])
    header = f"[PDF Page {page_num} | {banner}]" if banner else f"[PDF Page {page_num}]"
    return f"{header}\n{body}"


def retrieve_context(question: str):
    """Combine IDF-weighted multi-page keyword matching and semantic retrieval.

    Design goals:
    - Never prematurely drop complementary pages when a question spans multiple
      semesters, electives, labs, or syllabus+structure pages.
    - Prefer rare discriminative terms and exact structural headings over
      boilerplate words shared by most pages.
    - Keep single-page exact questions concise without flooding the context.
    - Respect ``TOP_K`` unique pages and preserve existing source metadata.
    """

    print("Running keyword search...")
    keyword_results, query_terms = _keyword_search_detailed(question, top_n=8)

    print("Running semantic search...")
    semantic_results = semantic_search(question)

    norm_q = normalize_text(question)
    query_term_set = set(query_terms)
    prefer_structure = bool(query_term_set & TABLE_QUERY_CUES)
    wants_syllabus_detail = bool(query_term_set & OBJECTIVE_QUERY_CUES)
    structural_targets = _extract_structural_targets(norm_q)
    subclauses = _split_query_subclauses(question)

    selected_sources: list[dict] = []
    used_pages: set[int] = set()
    covered_terms: set[str] = set()

    def _add_keyword_page(page_number: int) -> bool:
        if page_number in used_pages or len(selected_sources) >= TOP_K:
            return False
        entry = LEXICAL_INDEX["by_page"].get(page_number)
        if entry is None:
            return False
        selected_sources.append({
            "page_number": page_number,
            "chunk_id": "full_page",
            "text": entry["text"],
            "source_type": "keyword",
        })
        used_pages.add(page_number)
        covered_terms.update(query_term_set & entry["token_set"])
        return True

    def _add_semantic_chunk(item: dict) -> bool:
        page_number = item["page_number"]
        if page_number in used_pages or len(selected_sources) >= TOP_K:
            return False
        selected_sources.append({
            **item,
            "source_type": "semantic",
        })
        used_pages.add(page_number)
        entry = LEXICAL_INDEX["by_page"].get(page_number)
        if entry is not None:
            covered_terms.update(query_term_set & entry["token_set"])
        return True

    # 1. If the question asks about explicit structural headings (e.g., multiple
    #    semesters or electives), guarantee the best matching page for each.
    target_pages_added = 0
    for target in structural_targets:
        # When a question mentions a specific year/sem AND also asks for detailed
        # syllabus/objectives (not just table credits), still include the table page
        # so category/credits/semester are grounded.
        best_target = _best_page_for_target(
            target,
            query_terms,
            prefer_structure=(prefer_structure or target["kind"] == "elective" or wants_syllabus_detail),
        )
        if best_target is not None:
            # Avoid injecting a generic semester table for pure topic questions that
            # happen to mention "IV Year I Semester" unless table/category/credit info
            # is actually asked OR the page contains a rare query term/phrase.
            entry = LEXICAL_INDEX["by_page"][best_target["page_number"]]
            has_rare_match = any(
                _term_idf(t) >= 2.2 and t in entry["token_set"]
                for t in query_terms
                if t not in {"i", "ii", "iii", "iv", "v", "year", "semester"}
            )
            if prefer_structure or target["kind"] == "elective" or len(structural_targets) >= 2 or has_rare_match:
                if _add_keyword_page(best_target["page_number"]):
                    target_pages_added += 1

    # 2. For compound questions (e.g., two labs, or "which semester is X + Unit III"),
    #    ensure each informative sub-clause contributes its best distinct matching page.
    #    Evaluate ``prefer_structure`` per sub-clause so a semester clause prefers the
    #    course-structure table while a lab/syllabus clause prefers the syllabus page.
    #    Require a rare phrase hit or very strong coverage so generic words like
    #    "classic" or "unit iii" cannot pull in unrelated pages.
    if subclauses and len(selected_sources) < TOP_K:
        for clause in subclauses:
            # Skip anaphoric sub-clauses (e.g., "methods taught in its Unit III")
            # whose subject lives in another clause; searching them in isolation
            # pulls in unrelated courses that happen to contain "Unit III".
            if re.search(r"\b(?:its|their)\b", clause, re.IGNORECASE):
                continue
            clause_terms = set(_tokenize_canonical(normalize_text(clause), drop_stopwords=True))
            clause_prefer_struct = bool(clause_terms & TABLE_QUERY_CUES)
            clause_results, _ = _score_pages_idf(clause, prefer_structure=clause_prefer_struct)
            if not clause_results:
                continue
            top_clause = clause_results[0]
            if top_clause["page_number"] in used_pages:
                continue
            new_terms = (top_clause["matched_terms"] & query_term_set) - covered_terms
            new_idf = sum(_term_idf(t) for t in new_terms)
            has_phrase = bool(top_clause["matched_phrases"])
            if has_phrase and top_clause["idf_coverage"] >= 0.50:
                if new_idf >= 1.2 or (clause_prefer_struct and top_clause["is_structure_page"]):
                    _add_keyword_page(top_clause["page_number"])
            elif top_clause["idf_coverage"] >= 0.70 and new_idf >= 2.2:
                _add_keyword_page(top_clause["page_number"])

    # 3. Ensure the top overall IDF keyword page(s) with strong score +
    #    rare-phrase hits are included.
    if keyword_results and len(selected_sources) < TOP_K:
        top_kw = keyword_results[0]
        if top_kw["page_number"] not in used_pages and top_kw["score"] >= 0.45:
            _add_keyword_page(top_kw["page_number"])
        for item in keyword_results[1:3]:
            if len(selected_sources) >= TOP_K:
                break
            if item["page_number"] in used_pages:
                continue
            new_terms = (item["matched_terms"] & query_term_set) - covered_terms
            new_idf = sum(_term_idf(t) for t in new_terms)
            if item["score"] >= 0.80 and item["matched_phrases"] and new_idf >= 1.5:
                _add_keyword_page(item["page_number"])

    # 4. If a single page does NOT dominate OR high-IDF terms remain uncovered,
    #    pull in additional distinct high-scoring keyword pages covering new terms.
    runner_up = keyword_results[1] if len(keyword_results) > 1 else None
    single_dominant = (
        len(selected_sources) == 1
        and len(structural_targets) <= 1
        and not subclauses
        and keyword_results
        and keyword_results[0]["page_number"] in used_pages
        and _should_keep_single_page(keyword_results[0], runner_up)
        and not (prefer_structure and wants_syllabus_detail)
    )

    if not single_dominant and len(selected_sources) < TOP_K:
        for item in keyword_results:
            if len(selected_sources) >= TOP_K:
                break
            if item["page_number"] in used_pages:
                continue
            new_terms = (item["matched_terms"] & query_term_set) - covered_terms
            new_idf = sum(_term_idf(t) for t in new_terms)
            # Only add extra full pages when they contribute genuinely new
            # multi-term content (or match a rare query phrase) rather than
            # a single stray generic word.
            has_multi_new = len(new_terms) >= 2
            if item["score"] >= 0.60 and new_idf >= 1.8 and (has_multi_new or item["matched_phrases"]):
                # Also skip unrelated pages lacking any rare query phrase when
                # the top page already matched rare phrases.
                top_has_phrases = bool(keyword_results and keyword_results[0]["matched_phrases"])
                if top_has_phrases and not item["matched_phrases"] and len(new_terms) < 2:
                    continue
                if top_has_phrases and not item["matched_phrases"] and item["idf_coverage"] < 0.80:
                    continue
                _add_keyword_page(item["page_number"])

    # 5. Complement with semantic search hits when:
    #    - No pages selected yet, OR
    #    - High-IDF query terms are still uncovered, OR
    #    - Expected structural targets were not all matched.
    total_q_idf = sum(_term_idf(t) for t in query_terms)
    uncovered_idf = sum(_term_idf(t) for t in (query_term_set - covered_terms))
    coverage_ratio = (total_q_idf - uncovered_idf) / total_q_idf if total_q_idf > 0 else 1.0

    needs_semantic = (
        not selected_sources
        or coverage_ratio < 0.85
        or (len(structural_targets) >= 2 and target_pages_added < len(structural_targets))
    )

    if needs_semantic and len(selected_sources) < TOP_K:
        for item in semantic_results:
            if len(selected_sources) >= TOP_K:
                break
            if item["page_number"] in used_pages:
                continue
            # Keep context tight: after reaching 2+ pages, only add semantic chunks
            # that actually introduce uncovered high-IDF terms or are top-ranked matches.
            entry = LEXICAL_INDEX["by_page"].get(item["page_number"])
            new_idf = (
                sum(_term_idf(t) for t in ((entry["token_set"] & query_term_set) - covered_terms))
                if entry is not None else 0.0
            )
            if len(selected_sources) < 2 or new_idf >= 1.5:
                _add_semantic_chunk(item)

    # Sort multi-page selections gently so pages with the strongest overall match
    # (and rare-phrase hits) appear first for better MRR & retrieval metrics.
    if len(selected_sources) > 1:
        kw_score_map = {item["page_number"]: item["score"] for item in keyword_results}
        sem_dist_map = {}
        for item in semantic_results:
            pn = item["page_number"]
            if pn not in sem_dist_map or item["distance"] < sem_dist_map[pn]:
                sem_dist_map[pn] = item["distance"]

        target_page_set = set()
        for target in structural_targets:
            bt = _best_page_for_target(
                target,
                query_terms,
                prefer_structure=(prefer_structure or target["kind"] == "elective" or wants_syllabus_detail),
            )
            if bt is not None:
                target_page_set.add(bt["page_number"])

        def _rank_key(src: dict) -> tuple:
            pn = src["page_number"]
            is_target = 1 if pn in target_page_set else 0
            kw_s = kw_score_map.get(pn, 0.0)
            sem_bonus = max(0.0, 0.6 - sem_dist_map[pn]) if pn in sem_dist_map else 0.0
            return (
                1 if src["source_type"] == "keyword" else 0,
                round(kw_s + 0.35 * is_target + 0.5 * sem_bonus, 6),
                -pn,
            )

        selected_sources.sort(key=_rank_key, reverse=True)

    # Present pages in ascending PDF page order inside the LLM context string
    # with hoisted course/semester banners, while preserving relevance ranking
    # in ``selected_sources`` for retrieval metrics.
    ordered_for_llm = sorted(selected_sources, key=lambda src: int(src["page_number"]))
    context_parts = [_format_context_block(source) for source in ordered_for_llm]

    context = "\n\n".join(context_parts)

    return context, selected_sources


# --------------------------------------------------
# ANSWER GENERATION
# --------------------------------------------------


def generate_answer(question: str, context: str):

    system_prompt = """
You are CampusMind AI, an academic syllabus assistant.

Answer using ONLY the supplied PDF context.

IMPORTANT RULES FOR COURSE STRUCTURE, TABLES, AND PAGE ATTRIBUTION:

1. Each supplied page starts with a header: "[PDF Page N | <Semester / Course Banner>]".
   - STRICTLY isolate each page's facts under its OWN course, lab, semester, and elective.
   - NEVER copy or merge datasets, experiments, subjects, objectives, or notes from one course/lab/semester page into a different course/lab/semester heading.
2. Carefully distinguish YEAR from SEMESTER:
   - "IV YEAR I SEMESTER" means Fourth Year, First Semester (NOT Fourth Semester).
   - "III YEAR II SEMESTER" means Third Year, Second Semester.
   - When comparing two electives or semesters (for example, PE-I vs PE-II), state the exact semester from EACH page separately.
3. Preserve exact row alignment in course structure tables:
   - Lines formatted as "[Row N] ... | L=..., T=..., P=..., Credits=..." belong strictly to that single row.
   - NEVER borrow a Category, Elective number, or Credits value from a neighboring row.
4. Carefully interpret L-T-P-C / Credits:
   - L = Lecture hours, T = Tutorial hours, P = Practical/Lab hours, C / Credits = total course credits.
   - Never confuse L (Lecture hours, which may be 0 for labs or skill courses) with Credits.
5. Preserve exact course category names (Professional Core, Professional Elective-I/II/III/IV/V, Open Elective-I/II/III/IV, Skill Enhancement Course, Management Course, Audit Course, Internship).
6. Match exact requested sections:
   - If asked for "Course Objectives", read ONLY the "Course Objectives:" section — do NOT substitute Unit topics.
   - If asked for a specific Unit (e.g., Unit III), read ONLY that Unit — do NOT substitute Unit I or Unit II.
   - If asked about a "Note:", quote ONLY the note — do NOT substitute a separate section following it (such as Open Electives).
7. Never infer a semester from a subject's page number.

GENERAL RULES:

- Answer EVERY part of the student's question completely, including all numbered items (e.g., SWAYAM/NPTEL options) and multi-part details (e.g., both optimization AND regularization).
- Never invent facts or add outside definitions not stated in the PDF context.
- Cite the supporting PDF page number (e.g., "PDF Page 116") for key facts, citing only pages present in the supplied context.
- If evidence for a specific part of the question is missing from the supplied context, clearly state which part is missing.
- Keep the answer clear, structured, and student-friendly.
"""

    user_prompt = f"""
PDF CONTEXT:
{context}

STUDENT QUESTION:
{question}

Answer accurately using the PDF context.
"""

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": LLM_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            "stream": False,
            "think": False,
            "options": {
                "temperature": 0.1
            }
        },
        timeout=180
    )

    response.raise_for_status()

    data = response.json()

    return data["message"]["content"]


# --------------------------------------------------
# MAIN QUESTION FUNCTION
# --------------------------------------------------


def ask_question(question: str):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    print("\nRetrieving relevant syllabus information...")

    context, sources = retrieve_context(question)

    if not context:
        return {
            "question": question,
            "answer": (
                "The provided syllabus context does not contain "
                "enough information to answer this question."
            ),
            "sources": []
        }

    print("Generating answer using Qwen3...")

    answer = generate_answer(question, context)

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }


# --------------------------------------------------
# COMMAND-LINE INTERFACE
# --------------------------------------------------

if __name__ == "__main__":

    print("\n" + "=" * 60)
    print("CAMPUSMIND AI - HYBRID RAG ASSISTANT")
    print("=" * 60)

    while True:

        question = input(
            "\nAsk a question about the AI & DS syllabus "
            "(type 'exit' to quit): "
        )

        if question.lower().strip() in ["exit", "quit"]:
            print("Goodbye!")
            break

        try:
            result = ask_question(question)

            print("\n" + "=" * 60)
            print("GENERATED ANSWER")
            print("=" * 60)

            print(result["answer"])

            print("\n" + "=" * 60)
            print("RETRIEVED SOURCE PAGES")
            print("=" * 60)

            for source in result["sources"]:
                print(
                    f"Page {source['page_number']} "
                    f"({source['source_type']})"
                )

        except requests.RequestException as error:
            print(f"Ollama connection error: {error}")

        except Exception as error:
            print(f"Error: {error}")
