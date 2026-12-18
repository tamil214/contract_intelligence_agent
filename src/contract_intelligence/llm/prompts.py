"""Prompt construction for Contract Intelligence LLM calls.

Prompts now live in the versioned ``contract_intelligence.prompts`` library; this
module keeps the historical import path working.
"""

from contract_intelligence.models import Ticket
from contract_intelligence.prompts.ticket_summary import ticket_summary_prompt as _render


def ticket_summary_prompt(ticket: Ticket) -> str:
    """Build the prompt used to summarize a support ticket."""
    return _render(ticket)
