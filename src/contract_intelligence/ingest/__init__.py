"""Ingestion pipeline: load heterogeneous sources into one clean corpus."""

from contract_intelligence.ingest.pipeline import IngestReport, run_pipeline
from contract_intelligence.ingest.quality import QualityIssue, check_corpus
from contract_intelligence.ingest.settings import Settings
from contract_intelligence.models import Corpus

__all__ = [
    "Corpus",
    "IngestReport",
    "QualityIssue",
    "Settings",
    "check_corpus",
    "run_pipeline",
]
