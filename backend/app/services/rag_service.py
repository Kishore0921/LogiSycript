import logging
import re
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.core.config import settings
from app.db.models import Analysis, CodeEmbedding, Submission

logger = logging.getLogger("logisycript.rag")


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z_][a-zA-Z0-9_]{1,}", (text or "").lower()))


def _jaccard_similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def index_submission_metadata(
    db: Session,
    user_id: int,
    submission_id: int,
    weak_concept: Optional[str],
    language: str,
) -> None:
    """Record submission embedding metadata for user-isolated personalized retrieval."""
    try:
        existing = (
            db.query(CodeEmbedding)
            .filter(CodeEmbedding.submission_id == submission_id)
            .first()
        )
        if existing:
            return
        record = CodeEmbedding(
            submission_id=submission_id,
            user_id=user_id,
            weak_concept=weak_concept,
            language=language,
            chroma_id=f"user_{user_id}_sub_{submission_id}",
        )
        db.add(record)
        db.commit()
    except Exception as exc:
        logger.warning("Failed to record embedding metadata: %s", exc)
        db.rollback()


def retrieve_user_similar_mistakes(
    db: Session,
    user_id: int,
    weak_concept: Optional[str],
    language: Optional[str] = None,
    limit: int = 3,
) -> List[Dict]:
    """
    Retrieve past mistakes strictly isolated to `user_id`.
    Uses database similarity search over the user's own historical analyses
    as a deterministic, zero-external-dependency fallback when ChromaDB is unavailable.
    """
    if not settings.RAG_ENABLED:
        return []

    rows = (
        db.query(Analysis, Submission)
        .join(Submission, Analysis.submission_id == Submission.id)
        .filter(Submission.user_id == user_id)
        .order_by(desc(Analysis.created_at))
        .limit(30)
        .all()
    )

    query_tokens = _tokenize(f"{weak_concept or ''} {language or ''}")
    scored: List[tuple[float, Dict]] = []
    for analysis, submission in rows:
        doc_tokens = _tokenize(f"{analysis.weak_concept or ''} {submission.language} {submission.problem_statement or ''}")
        sim = _jaccard_similarity(query_tokens, doc_tokens)
        if analysis.weak_concept and weak_concept and analysis.weak_concept.lower() == weak_concept.lower():
            sim += 0.5
        scored.append((
            sim,
            {
                "submission_id": submission.id,
                "language": submission.language,
                "weak_concept": analysis.weak_concept,
                "total_score": analysis.total_score,
            },
        ))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item for _, item in scored[:limit]]


def build_personalized_context(mistakes: List[Dict]) -> str:
    if not mistakes:
        return ""
    lines = ["User's recent related areas needing practice:"]
    for m in mistakes:
        lines.append(
            f"- {m.get('language', 'Code')}: weak concept '{m.get('weak_concept') or 'general'}' (score {round(m.get('total_score', 0), 1)}/100)"
        )
    return "\n".join(lines)
