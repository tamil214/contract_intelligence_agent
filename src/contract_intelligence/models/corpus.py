"""Normalized corpus: the single schema all sources merge into."""

from pydantic import BaseModel, Field

from contract_intelligence.models.document import Document
from contract_intelligence.models.ticket import Ticket


class Corpus(BaseModel):
    """The clean, validated collection Contract Intelligence reasons over."""

    documents: list[Document] = Field(default_factory=list)
    tickets: list[Ticket] = Field(default_factory=list)
