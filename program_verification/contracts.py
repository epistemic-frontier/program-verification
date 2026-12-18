"""Metadata-only specification surface for Python functions.

The decorators below attach specification text to a function object.  They do
not wrap the function, evaluate the text, produce a proof obligation or claim
that a proof exists.  A verifier must read the source AST (not import the
target) and give the recorded clauses a semantics before any claim is made.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

_CONTRACT_ATTRIBUTE = "__pv_contract__"


@dataclass(frozen=True)
class Contract:
    """Specification clauses recorded on a function, in decoration order."""

    requires: tuple[str, ...] = ()
    ensures: tuple[str, ...] = ()


def contract_of(function: Callable[..., Any]) -> Contract:
    """Return the recorded contract, or the empty contract if there is none."""
    value = getattr(function, _CONTRACT_ATTRIBUTE, None)
    if value is None:
        return Contract()
    if not isinstance(value, Contract):
        raise TypeError("function carries a non-Contract verification attribute")
    return value


def _checked_clause(kind: str, text: str) -> str:
    if not isinstance(text, str) or not text.strip():
        raise ValueError(f"{kind} clause must be a non-empty string")
    return text.strip()


def requires(text: str) -> Callable[[F], F]:
    """Record one precondition clause without changing the function."""
    clause = _checked_clause("requires", text)

    def decorate(function: F) -> F:
        contract = contract_of(function)
        setattr(
            function,
            _CONTRACT_ATTRIBUTE,
            replace(contract, requires=(*contract.requires, clause)),
        )
        return function

    return decorate


def ensures(text: str) -> Callable[[F], F]:
    """Record one postcondition clause without changing the function."""
    clause = _checked_clause("ensures", text)

    def decorate(function: F) -> F:
        contract = contract_of(function)
        setattr(
            function,
            _CONTRACT_ATTRIBUTE,
            replace(contract, ensures=(*contract.ensures, clause)),
        )
        return function

    return decorate


def invariant(text: str) -> None:
    """No-op marker for a loop invariant; erased by a future front end."""
    _checked_clause("invariant", text)


def variant(text: str) -> None:
    """No-op marker for a loop variant; erased by a future front end."""
    _checked_clause("variant", text)
