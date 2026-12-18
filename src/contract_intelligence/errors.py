"""Custom error hierarchy for Contract Intelligence.

The hierarchy lets callers distinguish recoverable problems (bad input,
invalid state transitions) from fatal/internal ones:

- ``ValidationError`` / ``InvalidStateTransitionError`` are recoverable —
  the caller can fix the input or retry with a different state.
- ``ContractInternalError`` signals an unexpected failure that should not be
  swallowed.
"""


class ContractError(Exception):
    """Base class for all Contract Intelligence errors."""


class ValidationError(ContractError, ValueError):
    """Recoverable: input failed domain validation."""


class NotFoundError(ContractError):
    """Recoverable: a referenced entity does not exist."""


class InvalidStateTransitionError(ContractError):
    """Recoverable: an operation is not allowed in the current state."""


class ContractInternalError(ContractError):
    """Fatal: an unexpected internal failure."""


class LLMError(ContractError):
    """Base class for LLM call failures."""


class LLMProviderError(LLMError):
    """The model provider call failed or returned an unusable response."""


class LLMTimeoutError(LLMError):
    """The model provider call exceeded the configured timeout."""


class LLMInvalidOutputError(LLMError):
    """The model output failed schema validation after all retries."""


class LLMCostCapExceededError(LLMError):
    """A model call exceeded the configured per-call cost cap."""
