"""Evidence walk (RepoReuse Appendix B.1): pick LO-HI related symbols by clicking through the call graph.

Sources are supplied by the caller as `source_of(name) -> str`, so the walk stays testable without a checkout.
"""
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from bench.callgraph import Graph, neighbors
from bench.config import HI, LO, MAX_HOPS

_PROMPT = (Path(__file__).parent / "prompts" / "evidence.txt").read_text()
EVIDENCE_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"enum": ["expand", "stop"]},
        "choice": {"type": "integer"},
        "reason": {"type": "string"},
        "task_sketch": {"type": "string"},
    },
    "required": ["action", "reason", "task_sketch"],
}


@dataclass
class Pack:
    symbols: list[str]
    sketch: str


def _line(graph: Graph, name: str) -> str:
    return f"{name} — {graph.nodes[name].signature}"


def _block(graph: Graph, name: str, source_of: Callable[[str], str]) -> str:
    n = graph.nodes[name]
    return f"{name}\nSignature: {n.signature}\nDocstring: {n.doc}\nSource:\n{source_of(name)}"


def walk(graph: Graph, start: str, ask: Callable[[str, dict], dict | None], *, repo: str, round_ctx: str,
         rng: random.Random, source_of: Callable[[str], str], exclude: set[str] = frozenset()) -> Pack | None:
    """`exclude` (earlier-turn code) is never offered, so evidence past the start is original repo code."""
    got, sketch = [start], ""
    for _ in range(MAX_HOPS):
        menu = [n for n in neighbors(graph, got[-1]) if n not in got and n not in exclude]
        if not menu:
            break
        rng.shuffle(menu)  # no positional bias toward callers
        prompt = _PROMPT.format(
            repo_name=repo, round_ctx=round_ctx, lo=LO, hi=HI,
            collected="\n".join(f"- {_line(graph, n)}" for n in got),
            current_block=_block(graph, got[-1], source_of),
            menu="\n".join(f"{i}. {_line(graph, n)}" for i, n in enumerate(menu, 1)))
        reply = ask(prompt, EVIDENCE_SCHEMA)
        if reply is None:
            return None
        action, choice = reply.get("action"), reply.get("choice")
        sketch = reply.get("task_sketch") or sketch  # keep the latest non-empty one
        if action == "stop":
            break
        if action != "expand" or type(choice) is not int or not 1 <= choice <= len(menu):
            return None
        got.append(menu[choice - 1])
        if len(got) >= HI:
            break
    return Pack(got, sketch) if len(got) >= LO else None


def inject(graph: Graph, pack: Pack, used: set[str], rng: random.Random) -> str | None:
    """A first-party neighbor of a pack symbol that is neither used nor already in the pack."""
    pool = sorted({n for s in pack.symbols for n in neighbors(graph, s)} - used - set(pack.symbols))
    return rng.choice(pool) if pool else None


def start_symbol(graph: Graph, cands: list[str], taken: set[str], rng: random.Random) -> str:
    free = [c for c in sorted(cands) if c not in taken]
    if not free:
        raise ValueError("no candidate left to start from")
    return rng.choice(free)
