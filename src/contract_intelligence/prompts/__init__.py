"""Versioned prompt library for Contract Intelligence.

Prompts are first-class, versioned, templated assets. See ``base.Prompt``
for the model and ``golden`` for the regression harness.
"""

from contract_intelligence.prompts.base import Prompt, get_prompt, list_prompts, register
from contract_intelligence.prompts.chat import (
    CHAT_SYSTEM_V1,
    CHAT_USER_V1,
    JSON_SYSTEM_V1,
    RAG_ANSWER_SYSTEM_V1,
    RAG_ANSWER_USER_V1,
)
from contract_intelligence.prompts.ticket_summary import TICKET_SUMMARY_V1, ticket_summary_prompt

__all__ = [
    "CHAT_SYSTEM_V1",
    "CHAT_USER_V1",
    "JSON_SYSTEM_V1",
    "RAG_ANSWER_SYSTEM_V1",
    "RAG_ANSWER_USER_V1",
    "Prompt",
    "TICKET_SUMMARY_V1",
    "get_prompt",
    "list_prompts",
    "register",
    "ticket_summary_prompt",
]
