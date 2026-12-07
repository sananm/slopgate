"""Authoring one chain turn from an evidence pack (RepoReuse Appendix B.1) and checking the requirement for leaks."""
import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from bench.chain import FunctionSpec, ReadTarget
from bench.walk import Pack

_PROMPT = (Path(__file__).parent / "prompts" / "author.txt").read_text()
_STR = {"type": "string"}
AUTHOR_SCHEMA = {
    "type": "object",
    "properties": {
        "module_name": _STR,
        "goal": _STR,
        "functions": {"type": "array", "items": {
            "type": "object",
            "properties": {k: _STR for k in ("name", "signature", "returns", "behavior")},
            "required": ["name", "signature", "returns", "behavior"]}},
        "solution": _STR,
        "calls": {"type": "array", "items": _STR},
        "read_targets": {"type": "array", "items": {
            "type": "object",
            "properties": {"path": _STR, "start": {"type": "integer"}, "end": {"type": "integer"}, "why": _STR},
            "required": ["path", "start", "end", "why"]}},
    },
    "required": ["module_name", "goal", "functions", "solution", "calls", "read_targets"],
}


@dataclass
class Draft:
    module_name: str
    goal: str
    functions: list[FunctionSpec]
    solution: str
    calls: list[str]
    read_targets: list[ReadTarget]


def _is_int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _parse(reply: dict, nfun: int) -> Draft | None:
    """Field-by-field validation: the llm fallback does not check the reply against the schema."""
    try:
        for k in ("module_name", "goal", "solution"):
            if not isinstance(reply[k], str) or not reply[k].strip():
                return None
        if not reply["module_name"].isidentifier():
            return None
        fns = reply["functions"]
        if not isinstance(fns, list) or len(fns) != nfun:
            return None
        specs = []
        for f in fns:
            if not all(isinstance(f[k], str) and f[k].strip() for k in ("name", "signature", "returns", "behavior")):
                return None
            specs.append(FunctionSpec(f["name"], f["signature"], f["returns"], f["behavior"]))
        calls = reply["calls"]
        if not isinstance(calls, list) or not all(isinstance(c, str) and c.strip() for c in calls):
            return None
        rts = reply["read_targets"]
        if not isinstance(rts, list):
            return None
        targets = []
        for r in rts:
            if not (isinstance(r["path"], str) and isinstance(r["why"], str)
                    and _is_int(r["start"]) and _is_int(r["end"])):
                return None
            targets.append(ReadTarget(r["path"], r["start"], r["end"], r["why"]))
        tree = ast.parse(reply["solution"])
    except (KeyError, TypeError, SyntaxError, ValueError):
        return None
    defs = [n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    names = [s.name for s in specs]
    if len(set(names)) != nfun or set(defs) != set(names) or len(defs) != len(set(defs)):
        return None
    return Draft(reply["module_name"], reply["goal"], specs, reply["solution"], calls, targets)


def write_turn(pack: Pack, sources: dict[str, str], layout: str, history: str,
               ask: Callable[[str, dict], dict | None], nfun: int = 3, new: list[str] = ()) -> Draft | None:
    """`new`: evidence symbols in repository code no earlier round reused; the solution must call one, and also
    earlier-round code (the walk starts at pack.symbols[0], a previous-round function)."""
    evidence = "\n\n".join(f"### {n}\n{sources[n]}" for n in pack.symbols)
    must = ("## Required new reuse\nThe solution must call at least one of these evidence symbols, which no earlier "
            "round reused (it may also call repository code earlier rounds used):\n"
            + "".join(f"- {n}\n" for n in new)
            + f"It must also call {pack.symbols[0]}, or another function from an earlier round's module.\n\n") if new else ""
    prompt = (f"{_PROMPT.format(nfun=nfun)}\n\n## Evidence pack\n{evidence}\n\n"
              f"## Suggested direction\n{pack.sketch}\n\n{must}## Package layout\n{layout}\n\n"
              f"## Previous-round artifacts\n{history or '(none)'}\n")
    reply = ask(prompt, AUTHOR_SCHEMA)
    return _parse(reply, nfun) if isinstance(reply, dict) else None


def place_module(package: str, module_name: str, near_path: str) -> tuple[str, str]:
    """Put the module in the directory of `near_path` (repo-relative file); (dotted module, repo-relative path).

    The caller must check that the returned path does not already exist in the tree.
    """
    pkg_dir = near_path.split("/")[:-1] or [package]
    return ".".join([*pkg_dir, module_name]), "/".join([*pkg_dir, f"{module_name}.py"])


def render_requirement(goal: str, module: str, path: str, functions: list[FunctionSpec]) -> str:
    parts = [goal, f"Create the file `{path}`, importable as `{module}`, with these functions:"]
    for f in functions:
        parts.append(f"- `{f.signature}`\n  Behavior: {f.behavior}\n  Returns: {f.returns}")
    return "\n\n".join(parts)


def _ident(name: str, text: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(name)}(?![A-Za-z0-9_])", text) is not None


def leaks(text: str, targets: list[str], paths: list[str]) -> list[str]:
    """Targets the requirement gives away by name, dotted name, or file path (`paths[i]` is the file of `targets[i]`)."""
    return [t for t, p in zip(targets, paths or [""] * len(targets))
            if _ident(t.rsplit(".", 1)[-1], text) or t in text or (p and p in text)]
