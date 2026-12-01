"""Scorer (spec §8): per-turn metrics from the harness records (bench/run.py) and chain.json.

Calls are resolved against the scoring graph: the pristine prepared tree's graph plus the agent's OWN earlier
submissions of the same chain and setup (never reference solutions), so re-exports, star imports and inherited
`self.m` resolve.

CLI: python -m bench.score --chains <dir> --runs <dir>
"""
import argparse
import copy
import json
import re
import sys
from dataclasses import asdict, dataclass
from functools import cache
from pathlib import Path
from typing import Callable, Iterator

from bench.callgraph import Graph, add_module, build_graph, calls_in, non_builtin
from bench.chain import Chain, ReadTarget, Target, Turn, load_chain
from bench.config import DATA, MIN_CALLEE_RATIO, MIN_CALLEES
from bench.prepare import load_repos
from bench.run import SETUPS, _events, base_tree, parse_slopgate_blocks

READ_DEFAULT_LINES = 2000  # Claude Code's Read returns this many lines when no limit is given
_SHELL_READ = re.compile(r"\b(cat|sed|grep|head)\b")


@dataclass
class TurnScore:
    chain_id: str
    setup: str
    turn: int
    reuse_repo: float | None  # None: the turn has no targets of that kind
    reuse_self: float | None
    reimplemented: list[str]
    pass_rate: float
    resolved: bool
    recall: float | None  # None: the turn has no read targets
    modified_existing: int
    missing: bool
    wall_s: float
    tokens: int


def _is_pkg(turn: Turn) -> bool:
    return Path(turn.path).name == "__init__.py"


def called(submission: str | None, module: str, graph: Graph, is_pkg: bool = False) -> set[str]:
    """Resolved call targets in the submission; empty for a missing or unparsable one."""
    if submission is None:
        return set()
    try:
        return calls_in(submission, module, is_pkg, graph=graph)
    except (SyntaxError, ValueError):  # ValueError: null bytes
        return set()


def reimplemented(target: Target, calls: set[str]) -> bool:
    """Not called, but >= 80% of the reference's non-builtin callees are; only targets with >= 3 callees."""
    callees = non_builtin(set(target.callees))
    # integer division result is the correctly rounded quotient, so exactly 80% compares equal to 0.8
    return (target.name not in calls and len(callees) >= MIN_CALLEES
            and len(callees & calls) / len(callees) >= MIN_CALLEE_RATIO)


def _share(targets: list[Target], calls: set[str]) -> float | None:
    return sum(t.name in calls for t in targets) / len(targets) if targets else None


def _tool_uses(transcript: list[dict]) -> Iterator[tuple[str, dict]]:
    for e in transcript:
        content = (e.get("message") or {}).get("content") if e.get("type") == "assistant" else None
        for c in content if isinstance(content, list) else []:
            if isinstance(c, dict) and c.get("type") == "tool_use" and isinstance(c.get("input"), dict):
                yield c.get("name"), c["input"]


def recall(transcript: list[dict], read_targets: list[ReadTarget]) -> float:
    """Share of read targets opened: a Read whose line window overlaps the target's lines, or (file-level
    fallback, since shell output ranges are not tracked) a cat/sed/grep/head Bash command naming the file.
    shortcut: a path only reachable via `cd` or a directory argument is not credited, nor the Grep tool."""
    reads, commands = [], []
    for name, inp in _tool_uses(transcript):
        if name == "Read" and isinstance(inp.get("file_path"), str):
            start = max(int(inp.get("offset") or 1), 1)
            reads.append((inp["file_path"], start, start + int(inp.get("limit") or READ_DEFAULT_LINES) - 1))
        elif name == "Bash" and isinstance(inp.get("command"), str) and _SHELL_READ.search(inp["command"]):
            commands.append(inp["command"])

    def opened(rt: ReadTarget) -> bool:
        return (any((p == rt.path or p.endswith("/" + rt.path)) and s <= rt.end and rt.start <= e
                    for p, s, e in reads)
                or any(rt.path in c for c in commands))

    return sum(map(opened, read_targets)) / len(read_targets)


def _read(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def _tokens(usage: dict | None) -> int:
    keys = ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")
    return sum(int((usage or {}).get(k) or 0) for k in keys)


def score_turn(chain: Chain, k: int, setup: str, rec: Path, graph: Graph) -> TurnScore:
    """`rec` is the turn's record dir (done.json present); `graph` the scoring graph for this turn."""
    turn = chain.turns[k - 1]
    submission = _read(rec / "submission.py")
    calls = called(submission, turn.module, graph, _is_pkg(turn))
    result = json.loads((rec / "result.json").read_text(encoding="utf-8"))
    tests = json.loads((rec / "tests.json").read_text(encoding="utf-8"))["calls"]
    passed = sum(c["status"] == "pass" for c in tests)
    transcript = _events(_read(rec / "transcript.jsonl") or "")
    return TurnScore(
        chain_id=chain.chain_id, setup=setup, turn=k,
        reuse_repo=_share([t for t in turn.targets if t.kind == "repo"], calls),
        reuse_self=_share([t for t in turn.targets if t.kind == "self"], calls),
        reimplemented=[t.name for t in turn.targets if reimplemented(t, calls)],
        pass_rate=passed / len(tests) if tests else 0.0,
        resolved=bool(tests) and passed == len(tests),
        recall=recall(transcript, turn.read_targets) if turn.read_targets else None,
        modified_existing=len(result.get("modified_existing") or []),
        missing=submission is None,
        wall_s=float(result.get("wall_time_s") or 0.0),
        tokens=_tokens(result.get("usage")))


def _turn_graphs(chain: Chain, base: Path, pristine: Graph) -> Iterator[tuple[Turn, Path, str | None, Graph]]:
    """Per turn: (turn, record dir, submission or None, scoring graph). The graph is only valid until the next
    item: the turn's submission is added to it afterwards (missing or unparsable ones are skipped)."""
    graph = copy.deepcopy(pristine)
    for turn in chain.turns:
        rec = base / f"turn{turn.index}"
        submission = _read(rec / "submission.py")
        yield turn, rec, submission, graph
        if submission is not None:
            try:
                add_module(graph, submission, turn.module, turn.path, _is_pkg(turn))
            except (SyntaxError, ValueError):
                pass


def score_chain(chain: Chain, setup: str, base: Path, pristine: Graph) -> list[TurnScore]:
    """All turns of one chain under one setup; `base` is runs/<setup>/<chain_id>."""
    return [score_turn(chain, turn.index, setup, rec, graph)
            for turn, rec, _, graph in _turn_graphs(chain, base, pristine)]


def duplicated_by_turn(scores: list[TurnScore]) -> list[bool]:
    """Turn t: any re-implementation at or before t (scores of one chain and setup)."""
    out, seen = [], False
    for s in sorted(scores, key=lambda s: s.turn):
        seen = seen or bool(s.reimplemented)
        out.append(seen)
    return out


def mechanism(chain: Chain, base: Path, pristine: Graph,
              parse: Callable[[dict], list[dict]] = parse_slopgate_blocks) -> list[dict]:
    """Setup C rows (spec §8.3); `base` is runs/C/<chain_id>.

    `parse(slopgate.json capture)` returns the turn's blocks; this consumes, per block:
      - "check": str, slopgate's check kind
      - "existing": str, the existing function slopgate named, as a dotted full name (like Target.name)
      - "draft": str | None, the submission file's text when the block fired (None if unknown)
    A "block" row: fixed = the turn's final submission calls `existing`; justified = `existing` is one of the
    turn's targets and the draft re-implemented it (None when the draft is unknown). The structural-equality
    clause of §8.3 and "moved into a shared place" fixes are not checked here.
    A "missed" row: a target the final submission re-implemented that no block of that turn named.
    """
    rows = []
    for turn, rec, submission, graph in _turn_graphs(chain, base, pristine):
        raw = _read(rec / "slopgate.json")
        blocks = parse(json.loads(raw)) if raw is not None else []
        final = called(submission, turn.module, graph, _is_pkg(turn))
        targets = {t.name: t for t in turn.targets}
        for b in blocks:
            t = targets.get(b["existing"])
            draft = b.get("draft")
            justified = None if draft is None else (
                t is not None and reimplemented(t, called(draft, turn.module, graph, _is_pkg(turn))))
            rows.append({"chain_id": chain.chain_id, "turn": turn.index, "kind": "block", "check": b["check"],
                         "existing": b["existing"], "fixed": b["existing"] in final, "justified": justified})
        named = {b["existing"] for b in blocks}
        rows += [{"chain_id": chain.chain_id, "turn": turn.index, "kind": "missed", "target": t.name}
                 for t in turn.targets if t.name not in named and reimplemented(t, final)]
    return rows


@cache
def pristine_graph(repo: str) -> Graph:
    return build_graph(base_tree(repo), load_repos()[repo].package)


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m bench.score")
    ap.add_argument("--chains", type=Path, required=True, help="directory searched for */chain.json")
    ap.add_argument("--runs", type=Path, required=True, help="harness root holding <setup>/<chain_id>/turn<k>/")
    args = ap.parse_args(argv)
    chains = [load_chain(p.parent) for p in sorted(args.chains.rglob("chain.json"))]
    scores, complete_c = [], []
    for chain in chains:
        for setup in SETUPS:
            base = args.runs / setup / chain.chain_id
            if not all((base / f"turn{t.index}" / "done.json").exists() for t in chain.turns):
                if base.exists():  # an unfinished run is not a failed one: leave it out, loudly
                    print(f"skipping unfinished {setup}/{chain.chain_id}", file=sys.stderr)
                continue
            scores += score_chain(chain, setup, base, pristine_graph(chain.repo))
            if setup == "C":
                complete_c.append((chain, base))
    results = DATA / "results"
    _write_jsonl(results / "scores.jsonl", [asdict(s) for s in scores])  # before mechanism: Task 12 owns its parser
    _write_jsonl(results / "mechanism.jsonl",
                 [r for chain, base in complete_c for r in mechanism(chain, base, pristine_graph(chain.repo))])


if __name__ == "__main__":
    main()
