"""Untrusted reference model for ``imp-int-v0``.

This module defines a small imperative language, an executable semantics, and
a verification-condition generator.  It is a model for experiments: it is not
the Metamath proof layer and none of its outputs is machine-checked.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Expressions


@dataclass(frozen=True)
class IntVar:
    name: str


@dataclass(frozen=True)
class IntConst:
    value: int


@dataclass(frozen=True)
class IntUnary:
    op: str
    operand: IntExpr


@dataclass(frozen=True)
class IntBinary:
    op: str
    left: IntExpr
    right: IntExpr


@dataclass(frozen=True)
class IntCall:
    """A pure mathematical function symbol in a specification."""

    name: str
    args: tuple[IntExpr, ...]


IntExpr = IntVar | IntConst | IntUnary | IntBinary | IntCall


@dataclass(frozen=True)
class BoolConst:
    value: bool


@dataclass(frozen=True)
class BoolNot:
    operand: BoolExpr


@dataclass(frozen=True)
class BoolAnd:
    left: BoolExpr
    right: BoolExpr


@dataclass(frozen=True)
class BoolOr:
    left: BoolExpr
    right: BoolExpr


@dataclass(frozen=True)
class BoolImplies:
    premise: BoolExpr
    conclusion: BoolExpr


@dataclass(frozen=True)
class Compare:
    op: str
    left: IntExpr
    right: IntExpr


BoolExpr = BoolConst | BoolNot | BoolAnd | BoolOr | BoolImplies | Compare


# ---------------------------------------------------------------------------
# Statements


@dataclass(frozen=True)
class Skip:
    pass


@dataclass(frozen=True)
class Assign:
    target: str
    value: IntExpr


@dataclass(frozen=True)
class Sequence:
    first: Stmt
    second: Stmt


@dataclass(frozen=True)
class If:
    condition: BoolExpr
    then_branch: Stmt
    else_branch: Stmt


@dataclass(frozen=True)
class While:
    condition: BoolExpr
    invariants: tuple[BoolExpr, ...]
    variant: IntExpr | None
    body: Stmt


Stmt = Skip | Assign | Sequence | If | While


def conjoin(expressions: Iterable[BoolExpr]) -> BoolExpr:
    """Combine expressions with ``and``, using True for the empty case."""
    items = list(expressions)
    if not items:
        return BoolConst(True)
    result = items[0]
    for item in items[1:]:
        result = BoolAnd(result, item)
    return result


def implication(premise: BoolExpr, conclusion: BoolExpr) -> BoolExpr:
    return BoolImplies(premise, conclusion)


# ---------------------------------------------------------------------------
# Substitution


def substitute_int(expression: IntExpr, name: str, replacement: IntExpr) -> IntExpr:
    """Capture-free substitution; the language has no binders."""
    if isinstance(expression, IntVar):
        return replacement if expression.name == name else expression
    if isinstance(expression, IntConst):
        return expression
    if isinstance(expression, IntUnary):
        return IntUnary(expression.op, substitute_int(expression.operand, name, replacement))
    if isinstance(expression, IntBinary):
        return IntBinary(
            expression.op,
            substitute_int(expression.left, name, replacement),
            substitute_int(expression.right, name, replacement),
        )
    return IntCall(
        expression.name,
        tuple(substitute_int(arg, name, replacement) for arg in expression.args),
    )


def substitute_bool(expression: BoolExpr, name: str, replacement: IntExpr) -> BoolExpr:
    if isinstance(expression, BoolConst):
        return expression
    if isinstance(expression, BoolNot):
        return BoolNot(substitute_bool(expression.operand, name, replacement))
    if isinstance(expression, BoolAnd):
        return BoolAnd(
            substitute_bool(expression.left, name, replacement),
            substitute_bool(expression.right, name, replacement),
        )
    if isinstance(expression, BoolOr):
        return BoolOr(
            substitute_bool(expression.left, name, replacement),
            substitute_bool(expression.right, name, replacement),
        )
    if isinstance(expression, BoolImplies):
        return BoolImplies(
            substitute_bool(expression.premise, name, replacement),
            substitute_bool(expression.conclusion, name, replacement),
        )
    return Compare(
        expression.op,
        substitute_int(expression.left, name, replacement),
        substitute_int(expression.right, name, replacement),
    )


# ---------------------------------------------------------------------------
# Executable reference semantics


class ExecutionLimitExceeded(RuntimeError):
    """The reference interpreter stopped before reaching a final state."""


def _binary_int(op: str, left: int, right: int) -> int:
    if op == "+":
        return left + right
    if op == "-":
        return left - right
    if op == "*":
        return left * right
    if op == "//":
        return left // right
    if op == "%":
        return left % right
    raise ValueError(f"unsupported integer operator: {op}")


def evaluate_int(
    expression: IntExpr,
    state: Mapping[str, int],
    functions: Mapping[str, Callable[..., int]] | None = None,
) -> int:
    if isinstance(expression, IntVar):
        return state[expression.name]
    if isinstance(expression, IntConst):
        return expression.value
    if isinstance(expression, IntUnary):
        if expression.op == "-":
            return -evaluate_int(expression.operand, state, functions)
        raise ValueError(f"unsupported unary operator: {expression.op}")
    if isinstance(expression, IntBinary):
        return _binary_int(
            expression.op,
            evaluate_int(expression.left, state, functions),
            evaluate_int(expression.right, state, functions),
        )
    table = {"fact": math.factorial} if functions is None else functions
    if expression.name not in table:
        raise ValueError(f"unknown pure function: {expression.name}")
    return table[expression.name](
        *(evaluate_int(arg, state, functions) for arg in expression.args)
    )


def evaluate_bool(
    expression: BoolExpr,
    state: Mapping[str, int],
    functions: Mapping[str, Callable[..., int]] | None = None,
) -> bool:
    if isinstance(expression, BoolConst):
        return expression.value
    if isinstance(expression, BoolNot):
        return not evaluate_bool(expression.operand, state, functions)
    if isinstance(expression, BoolAnd):
        return evaluate_bool(expression.left, state, functions) and evaluate_bool(
            expression.right, state, functions
        )
    if isinstance(expression, BoolOr):
        return evaluate_bool(expression.left, state, functions) or evaluate_bool(
            expression.right, state, functions
        )
    if isinstance(expression, BoolImplies):
        return not evaluate_bool(expression.premise, state, functions) or evaluate_bool(
            expression.conclusion, state, functions
        )
    left = evaluate_int(expression.left, state, functions)
    right = evaluate_int(expression.right, state, functions)
    if expression.op == "==":
        return left == right
    if expression.op == "!=":
        return left != right
    if expression.op == "<":
        return left < right
    if expression.op == "<=":
        return left <= right
    if expression.op == ">":
        return left > right
    if expression.op == ">=":
        return left >= right
    raise ValueError(f"unsupported comparison: {expression.op}")


def execute(
    statement: Stmt,
    state: Mapping[str, int],
    *,
    step_limit: int = 10_000,
    functions: Mapping[str, Callable[..., int]] | None = None,
) -> dict[str, int]:
    """Run a program and return the final state.

    The only loop is ``while``; the limit counts loop-body executions so an
    accidental divergence fails the test instead of hanging.
    """
    environment = dict(state)
    remaining = [step_limit]

    def visit(current: Stmt) -> None:
        if isinstance(current, Skip):
            return
        if isinstance(current, Assign):
            environment[current.target] = evaluate_int(current.value, environment, functions)
            return
        if isinstance(current, Sequence):
            visit(current.first)
            visit(current.second)
            return
        if isinstance(current, If):
            if evaluate_bool(current.condition, environment, functions):
                visit(current.then_branch)
            else:
                visit(current.else_branch)
            return
        while evaluate_bool(current.condition, environment, functions):
            remaining[0] -= 1
            if remaining[0] < 0:
                raise ExecutionLimitExceeded("loop-step limit exceeded")
            visit(current.body)

    visit(statement)
    return environment


# ---------------------------------------------------------------------------
# Verification-condition generation (partial correctness)


def vc(statement: Stmt, postcondition: BoolExpr) -> BoolExpr:
    """Return a partial-correctness VC in the style of the annotated language.

    Validity of ``pre -> vc(program, post)`` implies the corresponding Hoare
    triple.  Validity itself is not checked here.
    """
    if isinstance(statement, Skip):
        return postcondition
    if isinstance(statement, Assign):
        return substitute_bool(postcondition, statement.target, statement.value)
    if isinstance(statement, Sequence):
        return vc(statement.first, vc(statement.second, postcondition))
    if isinstance(statement, If):
        return BoolAnd(
            implication(statement.condition, vc(statement.then_branch, postcondition)),
            implication(
                BoolNot(statement.condition),
                vc(statement.else_branch, postcondition),
            ),
        )
    if not statement.invariants:
        raise ValueError("while requires at least one invariant annotation")
    invariant = conjoin(statement.invariants)
    guard = statement.condition
    return BoolAnd(
        BoolAnd(
            invariant,
            implication(
                BoolAnd(invariant, guard),
                vc(statement.body, invariant),
            ),
        ),
        implication(
            BoolAnd(invariant, BoolNot(guard)),
            postcondition,
        ),
    )
    raise AssertionError("unreachable")


# ---------------------------------------------------------------------------
# Display


def format_int(expression: IntExpr) -> str:
    if isinstance(expression, IntVar):
        return expression.name
    if isinstance(expression, IntConst):
        return str(expression.value)
    if isinstance(expression, IntUnary):
        return f"({expression.op}{format_int(expression.operand)})"
    if isinstance(expression, IntBinary):
        return f"({format_int(expression.left)} {expression.op} {format_int(expression.right)})"
    arguments = ", ".join(format_int(arg) for arg in expression.args)
    return f"{expression.name}({arguments})"


def format_bool(expression: BoolExpr) -> str:
    if isinstance(expression, BoolConst):
        return "True" if expression.value else "False"
    if isinstance(expression, BoolNot):
        return f"(not {format_bool(expression.operand)})"
    if isinstance(expression, BoolAnd):
        return f"({format_bool(expression.left)} and {format_bool(expression.right)})"
    if isinstance(expression, BoolOr):
        return f"({format_bool(expression.left)} or {format_bool(expression.right)})"
    if isinstance(expression, BoolImplies):
        return f"({format_bool(expression.premise)} -> {format_bool(expression.conclusion)})"
    return f"({format_int(expression.left)} {expression.op} {format_int(expression.right)})"
