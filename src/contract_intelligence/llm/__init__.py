"""LLM integration: providers, schemas, reliable client, telemetry."""

from contract_intelligence.llm.client import LLMClient
from contract_intelligence.llm.prompts import ticket_summary_prompt
from contract_intelligence.llm.provider import LLMCompletion, LLMProvider, OpenAICompatibleProvider
from contract_intelligence.llm.schemas import LLMUsage, TicketSummary
from contract_intelligence.llm.telemetry import LLMCallRecord, TelemetryStore

__all__ = [
    "LLMCallRecord",
    "LLMClient",
    "LLMCompletion",
    "LLMProvider",
    "LLMUsage",
    "OpenAICompatibleProvider",
    "TelemetryStore",
    "TicketSummary",
    "ticket_summary_prompt",
]
