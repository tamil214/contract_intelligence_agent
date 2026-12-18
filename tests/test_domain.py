"""Tests for the CB-02 contract domain report."""

from contract_intelligence.domain import build_report
from contract_intelligence.models import Corpus, Document, Ticket


def test_build_report_extracts_contract_signals() -> None:
    corpus = Corpus(
        documents=[
            Document(
                id="C1",
                title="MSA",
                source_uri="file:///msa.md",
                content="Payment due in 30 days. Liability capped. Termination needs notice.",
            )
        ],
        tickets=[
            Ticket(
                id="T1", title="Review MSA", requester="counsel@x.com", description="obligations"
            )
        ],
    )
    report = build_report(corpus)
    assert report["product"] == "Contract Intelligence"
    assert report["obligations"]
    assert report["dates"]
    assert report["risk_clauses"]
    assert "C1" in report["citation_documents"]
