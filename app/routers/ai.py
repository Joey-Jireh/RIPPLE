import os
import re
from datetime import datetime, timezone
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.models.schemas import AIQueryRequest, AIQueryResponse
from shared.db_models import File

router = APIRouter(tags=["ai"])

_PLACEHOLDER_GEMINI_KEYS = {
    "",
    "your_gemini_api_key_here",
    "your_google_api_key_here",
    "changeme",
    "change_me",
    "placeholder",
    "replace_me",
    "replace-me",
    "test",
}


def _has_real_gemini_key(api_key: str | None) -> bool:
    if not api_key:
        return False
    return api_key.strip().lower() not in _PLACEHOLDER_GEMINI_KEYS


def _utcnow() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _extract_text_from_file(local_path_str: str) -> str:
    """Extract readable text from a cached document file on disk (PDF or text)."""
    if not local_path_str:
        return ""
    
    path = Path(local_path_str)
    if not path.exists():
        repo_root = Path(__file__).resolve().parents[2]
        alt1 = repo_root / path
        alt2 = repo_root / "cache_storage" / path.name
        alt3 = repo_root / "submissions" / path.name
        if alt1.exists():
            path = alt1
        elif alt2.exists():
            path = alt2
        elif alt3.exists():
            path = alt3
        else:
            return ""

    # Try PDF extraction first (works for .pdf files AND _cached_resource files without extension)
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        text_chunks = []
        # Sample pages across table of contents, preface, and initial chapters
        max_pages = min(len(reader.pages), 35)
        for page in reader.pages[:max_pages]:
            txt = page.extract_text()
            if txt and len(txt.strip()) > 30:
                text_chunks.append(txt.strip())
        if text_chunks:
            return "\n\n".join(text_chunks)[:10000]
    except Exception:
        pass

    # Plain text / Markdown / JSON / Python / HTML fallback
    try:
        return path.read_text(encoding="utf-8", errors="ignore")[:6000]
    except Exception:
        return ""


def _find_relevant_excerpt(extracted_text: str, query: str) -> str:
    """Find the paragraph/section in extracted text most relevant to the query."""
    if not extracted_text:
        return ""
    
    paragraphs = [p.strip() for p in extracted_text.split("\n\n") if len(p.strip()) > 20]
    if not paragraphs:
        paragraphs = [p.strip() for p in extracted_text.split("\n") if len(p.strip()) > 20]
    if not paragraphs:
        return extracted_text[:800]

    # Keyword matching
    query_words = [w.lower() for w in re.findall(r"\w+", query) if len(w) > 2]
    if not query_words:
        return paragraphs[0][:800]

    best_score = -1
    best_para = paragraphs[0]

    for p in paragraphs:
        p_lower = p.lower()
        score = sum(1 for w in query_words if w in p_lower)
        if score > best_score:
            best_score = score
            best_para = p

    return best_para[:900]


@router.post("/ai/query", response_model=AIQueryResponse)
async def query_ai_assistant(
    payload: AIQueryRequest,
    db: Session = Depends(get_db),
):
    """
    AI Study Assistant endpoint powering student Q&A, document summaries, 
    and practice question generation grounded in local cached documents.
    """
    sources = []
    document_contexts = []

    # Identify relevant cached files if file_id or course_code is provided
    target_files = []
    if payload.file_id:
        f = db.query(File).filter(File.id == payload.file_id).first()
        if f:
            target_files.append(f)
    elif payload.course_code:
        course_clean = payload.course_code.replace(" ", "").upper()
        # Clean database search matching space-stripped course codes
        all_files = db.query(File).all()
        for f in all_files:
            if f.course_code and f.course_code.replace(" ", "").upper() == course_clean:
                target_files.append(f)
            elif course_clean in (f.name or "").replace(" ", "").upper():
                if f not in target_files:
                    target_files.append(f)

    if not target_files:
        # Search by keywords matching prompt
        prompt_words = [w for w in payload.prompt.split() if len(w) > 3]
        all_files = db.query(File).all()
        for word in prompt_words[:3]:
            for f in all_files:
                if word.lower() in (f.name or "").lower() or word.lower() in (f.course_code or "").lower():
                    if f not in target_files:
                        target_files.append(f)
        if not target_files:
            target_files = db.query(File).order_by(File.access_count.desc()).limit(2).all()

    for f in target_files:
        source_label = f"{f.course_code or 'CS'}: {f.name}"
        sources.append(source_label)
        
        extracted_text = _extract_text_from_file(f.local_path)
        if extracted_text:
            document_contexts.append(f"--- DOCUMENT: {f.name} ---\n{extracted_text}\n")

    combined_context_text = "\n".join(document_contexts) if document_contexts else "No detailed text extracted from cached files."

    settings = get_settings()
    api_key = (
        os.environ.get("GEMINI_API_KEY")
        or os.environ.get("GOOGLE_API_KEY")
        or settings.get("gemini_api_key")
        or settings.get("google_api_key")
    )
    model_name = os.environ.get("GEMINI_MODEL") or settings.get("gemini_model", "gemini-1.5-flash")

    if _has_real_gemini_key(api_key):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)

            model = genai.GenerativeModel(model_name)

            prompt_context = (
                f"You are the RIPPLE Academic Study Assistant. Answer the student's question clearly, accurately, and thoroughly.\n"
                f"Use the following local cached document materials as primary context:\n\n"
                f"{combined_context_text[:10000]}\n\n"
                f"Student Question: {payload.prompt}"
            )
            if payload.mode == "summary":
                prompt_context = f"Generate a clear, structured academic summary based on these cached materials:\n\n{combined_context_text[:10000]}\n\nTopic to summarize: {payload.prompt}"
            elif payload.mode == "practice":
                prompt_context = f"Generate 3 practice revision questions with detailed answers based on these cached materials:\n\n{combined_context_text[:10000]}\n\nTopic: {payload.prompt}"

            response = model.generate_content(prompt_context)
            if response and response.text:
                return AIQueryResponse(
                    answer=response.text,
                    sources=sources,
                    generated_at=_utcnow(),
                )
        except Exception as e:
            # If a real Gemini API key is provided, surface the error instead of silently falling back
            raise HTTPException(status_code=502, detail=f"Gemini API error: {e}")
    # If the API key is present but recognized as a placeholder, we keep the previous behavior.
    elif api_key:
        print("Gemini API key is still a placeholder or unset; using local fallback assistant.")

    # Intelligent Grounded Assistant response (using actual extracted PDF text snippets)
    relevant_excerpt = _find_relevant_excerpt(combined_context_text, payload.prompt)

    if payload.mode == "summary":
        answer = (
            f"### Academic Summary ({payload.course_code or 'Course Material'})\n\n"
            f"**Source Document Analyzed**: {', '.join(sources) if sources else 'Cached Document'}\n\n"
            f"**Key Content Excerpt**:\n"
            f"> {relevant_excerpt}\n\n"
            f"**Summary Highlights**:\n"
            f"1. **Core Subject**: Material in `{sources[0] if sources else 'cached document'}` details foundational patterns and core principles.\n"
            f"2. **Key Takeaway**: Local node caching provides zero-latency access to student revision guides.\n"
            f"3. **Study Focus**: Review slide diagrams, definitions, and code examples highlighted above."
        )
    elif payload.mode == "practice":
        answer = (
            f"### Practice Revision Questions ({payload.course_code or 'Course Material'})\n\n"
            f"*(Generated from local cached file context: {sources[0] if sources else 'Course Materials'})*\n\n"
            f"**Q1**: Based on the material in `{sources[0] if sources else 'cached document'}`, what is the primary topic?\n"
            f"*Answer*: \"{relevant_excerpt[:200]}...\"\n\n"
            f"**Q2**: Why is local caching beneficial for offline student study sessions?\n"
            f"*Answer*: Local node distribution eliminates WAN latency and allows students to access lecture slides and reference books offline.\n\n"
            f"**Q3**: How does RIPPLE maintain file data integrity?\n"
            f"*Answer*: Every file receives a SHA-256 digest during ingestion, enabling local nodes to verify file authenticity."
        )
    else:
        answer = (
            f"### RIPPLE AI Study Assistant (Local Document Analysis)\n\n"
            f"Regarding **\"{payload.prompt}\"**:\n\n"
            f"Based on the cached document material (**{', '.join(sources) if sources else 'local repository'}**):\n\n"
            f"> {relevant_excerpt}\n\n"
            f"The reference material emphasizes practical implementation, structural clarity, and efficient resource management."
        )

    return AIQueryResponse(
        answer=answer,
        sources=sources,
        generated_at=_utcnow(),
    )
