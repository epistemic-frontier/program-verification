"""The boolean-copy-v1 fragment. Read source as data, never as a proof script."""

from __future__ import annotations

import ast
from dataclasses import dataclass

SIGNATURE = "def both(x: bool, y: bool) -> bool:"


@dataclass(frozen=True)
class Paths:
    guard: str
    when_true: str
    when_false: str

    def result(self, x: object, y: object) -> bool:
        if type(x) is not bool or type(y) is not bool:
            raise TypeError("exact built-in booleans required")
        inputs = {"ph": x, "ps": y}
        return inputs[self.when_true if inputs[self.guard] else self.when_false]

    def obligation(self) -> str:
        """Substitute the path result in result <-> (x and y) before joining."""
        spec = r"( ph /\ ps )"
        yes = f"( {self.when_true} <-> {spec} )"
        no = f"( {self.when_false} <-> {spec} )"
        return f"|- ( T. -> if- ( {self.guard} , {yes} , {no} ) )"


def _read(expr: ast.expr | None, env: dict[str, str]) -> str:
    if isinstance(expr, ast.Name) and expr.id in env:
        return env[expr.id]
    raise ValueError("expected a defined local name")


def _copy(stmt: ast.stmt, env: dict[str, str]) -> dict[str, str]:
    match stmt:
        case ast.Assign(targets=[ast.Name(id="r")], value=rhs):
            return {**env, "r": _read(rhs, env)}
        case _:
            raise ValueError("expected r = <name>")


def translate(source: str) -> Paths:
    """Resolve the two assignments in execution order, preserving the skipped path."""
    tree = ast.parse(source)
    match tree.body:
        case [
            ast.FunctionDef(
                body=[first, ast.If(test=guard, body=[second], orelse=[]), ast.Return(value=out)]
            ) as fn
        ]:
            fn.body = [ast.Pass()]
            if ast.dump(tree) != ast.dump(ast.parse(SIGNATURE + " pass")):
                raise ValueError("unexpected function signature or decorator")
            before = _copy(first, {"x": "ph", "y": "ps"})
            return Paths(
                _read(guard, before), _read(out, _copy(second, before)), _read(out, before)
            )
        case _:
            raise ValueError("outside boolean-copy-v1")
