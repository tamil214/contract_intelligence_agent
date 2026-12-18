"""Domain report for the Contract Intelligence brief (CB-02)."""

import re
from typing import Any

from contract_intelligence.models import Corpus

_OBLIGATION_RE = re.compile(
    r"\b(must|shall|required|payment|termination|confidential|liability|indemnity|"
    r"renewal|notice|governing|arbitration|subprocessor|change order)\b",
    re.I,
)
_DATE_RE = re.compile(r"\b(?:net-)?\d+\s*(?:days?|weeks?|months?|years?)\b|\b\d{4}\b", re.I)
_RISK_RE = re.compile(
    r"\b(liability|indemnity|termination|confidentiality|governing|arbitration|uncapped|auto-renewal|subprocessor|breach)\b",
    re.I,
)


def _snippets(text: str, pattern: re.Pattern[str], limit: int = 3) -> list[str]:
    found: list[str] = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        if pattern.search(sentence) and sentence not in found:
            found.append(sentence.strip())
        if len(found) >= limit:
            break
    return found


def build_report(corpus: Corpus) -> dict[str, Any]:
    """Extract obligations, dates, and risk clauses with citations."""
    obligations: list[dict[str, str]] = []
    dates: list[dict[str, str]] = []
    risk_clauses: list[dict[str, str]] = []
    for doc in corpus.documents:
        for snippet in _snippets(doc.content, _OBLIGATION_RE):
            obligations.append({"document_id": doc.id, "title": doc.title, "snippet": snippet})
        for match in _DATE_RE.findall(doc.content):
            dates.append({"document_id": doc.id, "title": doc.title, "date": match})
        for snippet in _snippets(doc.content, _RISK_RE):
            risk_clauses.append({"document_id": doc.id, "title": doc.title, "snippet": snippet})

    return {
        "product": "Contract Intelligence",
        "document_count": len(corpus.documents),
        "ticket_count": len(corpus.tickets),
        "obligations": obligations[:25],
        "dates": dates[:25],
        "risk_clauses": risk_clauses[:25],
        "citation_documents": [d.id for d in corpus.documents],
        "counsel_questions": [
            "Which obligations are mandatory versus optional?",
            "Which dates drive renewal or termination notice?",
            "Which clauses create uncapped or broad liability?",
        ],
    }
