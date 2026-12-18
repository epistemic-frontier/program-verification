"""Untrusted front end for the tiny Python fragment used by the PFS examples.

Only the constructs needed by the current examples are accepted.  The parser
reads source as data; it does not import or execute the target module.  The
result is an ``imp-int-v0`` program and its parsed specification.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass

from . import imp


@dataclass(frozen=True)
class ImpFunction:
    name: str
    parameters: tuple[str, ...]
    requires: tuple[imp.BoolExpr, ...]
    ensures: tuple[imp.BoolExpr, ...]
    body: imp.Stmt


_INT_BINARY = {
    ast.Add: "+",
    ast.Sub: "-",
    ast.Mult: "*",
    ast.FloorDiv: "//",
    ast.Mod: "%",
}

_COMPARE = {
    ast.Eq: "==",
    ast.NotEq: "!=",
    ast.Lt: "<",
    ast.LtE: "<=",
    ast.Gt: ">",
    ast.GtE: ">=",
}


def _fail(node: ast.AST, message: str) -> ValueError:
    return ValueError(f"{message} at line {getattr(node, 'lineno', '?')}")


def _int_literal(node: ast.AST) -> int | None:
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    return None


def _string_literal(node: ast.AST) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    raise _fail(node, "expected a string literal")


def parse_int_expression(node: ast.AST, *, allow_calls: bool = False) -> imp.IntExpr:
    literal = _int_literal(node)
    if literal is not None:
        return imp.IntConst(literal)
    if isinstance(node, ast.Name):
        return imp.IntVar(node.id)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
        return imp.IntUnary("-", parse_int_expression(node.operand, allow_calls=allow_calls))
    if isinstance(node, ast.BinOp) and type(node.op) in _INT_BINARY:
        return imp.IntBinary(
            _INT_BINARY[type(node.op)],
            parse_int_expression(node.left, allow_calls=allow_calls),
            parse_int_expression(node.right, allow_calls=allow_calls),
        )
    if (
        allow_calls
        and isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and not node.keywords
    ):
        return imp.IntCall(
            node.func.id,
            tuple(parse_int_expression(arg, allow_calls=True) for arg in node.args),
        )
    raise _fail(node, "unsupported integer expression")


def parse_bool_expression(node: ast.AST, *, allow_calls: bool = False) -> imp.BoolExpr:
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return imp.BoolConst(node.value)
    if isinstance(node, ast.Compare):
        if len(node.ops) != 1 or type(node.ops[0]) not in _COMPARE:
            raise _fail(node, "only one supported comparison is allowed")
        return imp.Compare(
            _COMPARE[type(node.ops[0])],
            parse_int_expression(node.left, allow_calls=allow_calls),
            parse_int_expression(node.comparators[0], allow_calls=allow_calls),
        )
    if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
        values = [
            parse_bool_expression(value, allow_calls=allow_calls)
            for value in node.values
        ]
        if not values:
            raise _fail(node, "empty boolean operation")
        result = values[0]
        constructor = imp.BoolAnd if isinstance(node.op, ast.And) else imp.BoolOr
        for value in values[1:]:
            result = constructor(result, value)
        return result
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return imp.BoolNot(parse_bool_expression(node.operand, allow_calls=allow_calls))
    raise _fail(node, "unsupported boolean expression")


def _parse_spec_bool(text: str) -> imp.BoolExpr:
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError as error:
        raise ValueError(f"bad specification: {text!r}: {error}") from error
    return parse_bool_expression(tree.body, allow_calls=True)


def _parse_spec_int(text: str) -> imp.IntExpr:
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError as error:
        raise ValueError(f"bad specification: {text!r}: {error}") from error
    return parse_int_expression(tree.body, allow_calls=True)


def _decorator_clause(node: ast.AST) -> tuple[str, str]:
    if not (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"requires", "ensures"}
        and len(node.args) == 1
        and not node.keywords
    ):
        raise _fail(node, "unsupported function decorator")
    return node.func.id, _string_literal(node.args[0])


def _read_contract(
    node: ast.FunctionDef,
) -> tuple[tuple[imp.BoolExpr, ...], tuple[imp.BoolExpr, ...]]:
    requires: list[imp.BoolExpr] = []
    ensures: list[imp.BoolExpr] = []
    for decorator in node.decorator_list:
        kind, text = _decorator_clause(decorator)
        target = requires if kind == "requires" else ensures
        target.append(_parse_spec_bool(text))
    return tuple(requires), tuple(ensures)


def _marker(node: ast.stmt) -> tuple[str, str] | None:
    if not (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id in {"invariant", "variant"}
        and len(node.value.args) == 1
        and not node.value.keywords
    ):
        return None
    return node.value.func.id, _string_literal(node.value.args[0])


def _translate_block(statements: list[ast.stmt]) -> imp.Stmt:
    if not statements:
        return imp.Skip()
    result = _translate_statement(statements[0])
    for statement in statements[1:]:
        result = imp.Sequence(result, _translate_statement(statement))
    return result


def _translate_statement(node: ast.stmt) -> imp.Stmt:
    if isinstance(node, ast.Pass):
        return imp.Skip()
    if isinstance(node, ast.Assign):
        if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            raise _fail(node, "assignment target must be one name")
        return imp.Assign(
            node.targets[0].id,
            parse_int_expression(node.value),
        )
    if isinstance(node, ast.AugAssign):
        if not isinstance(node.target, ast.Name) or type(node.op) not in _INT_BINARY:
            raise _fail(node, "unsupported augmented assignment")
        return imp.Assign(
            node.target.id,
            imp.IntBinary(
                _INT_BINARY[type(node.op)],
                imp.IntVar(node.target.id),
                parse_int_expression(node.value),
            ),
        )
    if isinstance(node, ast.If):
        return imp.If(
            parse_bool_expression(node.test),
            _translate_block(node.body),
            _translate_block(node.orelse),
        )
    if isinstance(node, ast.While):
        invariants: list[imp.BoolExpr] = []
        variant: imp.IntExpr | None = None
        body: list[ast.stmt] = []
        for child in node.body:
            marker = _marker(child)
            if marker is None:
                body.append(child)
            elif marker[0] == "invariant":
                invariants.append(_parse_spec_bool(marker[1]))
            elif variant is not None:
                raise _fail(child, "more than one variant marker in a loop")
            else:
                variant = _parse_spec_int(marker[1])
        if not invariants:
            raise _fail(node, "while needs at least one invariant marker")
        return imp.While(
            parse_bool_expression(node.test),
            tuple(invariants),
            variant,
            _translate_block(body),
        )
    raise _fail(node, "unsupported statement")


def translate_function(source: str, name: str) -> ImpFunction:
    """Parse one top-level function from source without importing it."""
    try:
        module = ast.parse(source)
    except SyntaxError as error:
        raise ValueError(f"bad Python source: {error}") from error
    matches = [
        node
        for node in module.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    ]
    if len(matches) != 1:
        raise ValueError(f"expected exactly one top-level function named {name}")
    node = matches[0]
    arguments = node.args
    if (
        arguments.posonlyargs
        or arguments.kwonlyargs
        or arguments.vararg
        or arguments.kwarg
        or arguments.defaults
    ):
        raise _fail(node, "only plain positional parameters are supported")
    parameters = tuple(argument.arg for argument in arguments.args)
    if "result" in parameters:
        raise _fail(node, "the name result is reserved for the postcondition")

    requires, ensures = _read_contract(node)
    body: list[ast.stmt] = list(node.body)
    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
        if isinstance(body[0].value.value, str):
            body = body[1:]
    if not body or not isinstance(body[-1], ast.Return) or body[-1].value is None:
        raise _fail(node, "the function must end with a return expression")
    return_expression = parse_int_expression(body[-1].value)
    program = _translate_block(body[:-1])
    program = imp.Sequence(program, imp.Assign("result", return_expression))
    return ImpFunction(node.name, parameters, requires, ensures, program)


def verification_condition(function: ImpFunction) -> imp.BoolExpr:
    """The partial-correctness VC: pre implies vc(body, post)."""
    return imp.implication(
        imp.conjoin(function.requires),
        imp.vc(function.body, imp.conjoin(function.ensures)),
    )
