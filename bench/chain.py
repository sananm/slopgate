from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal


@dataclass
class FunctionSpec:
    name: str
    signature: str
    returns: str
    behavior: str


@dataclass
class TestCall:
    __test__ = False  # not a pytest class

    code: str
    expected: str  # a real repr


@dataclass
class ReadTarget:
    path: str
    start: int
    end: int
    why: str


@dataclass
class Target:
    name: str  # dotted full name, e.g. pkg.mod.Class.meth
    kind: Literal["repo", "self"]
    callees: list[str]  # reference version's non-builtin callees, dotted names


@dataclass
class Turn:
    index: int
    module: str
    path: str
    goal: str
    functions: list[FunctionSpec]
    requirement: str
    targets: list[Target]
    read_targets: list[ReadTarget]
    calls: list[TestCall]
    evidence: list[str]
    reference: str


@dataclass
class Chain:
    chain_id: str
    repo: str
    sha: str
    seed: int
    author_model: str
    prompt_version: int
    turns: list[Turn]


def save_chain(chain: Chain, out: Path, test_text: Callable[[Turn], str]) -> None:
    out.mkdir(parents=True, exist_ok=True)
    (out / "chain.json").write_text(json.dumps(asdict(chain), indent=2) + "\n")
    for turn in chain.turns:
        (out / f"turn{turn.index}_reference.py").write_text(turn.reference)
        (out / f"turn{turn.index}_test.py").write_text(test_text(turn))


def _turn(d: dict) -> Turn:
    return Turn(
        index=d["index"],
        module=d["module"],
        path=d["path"],
        goal=d["goal"],
        functions=[FunctionSpec(**f) for f in d["functions"]],
        requirement=d["requirement"],
        targets=[Target(**t) for t in d["targets"]],
        read_targets=[ReadTarget(**r) for r in d["read_targets"]],
        calls=[TestCall(**c) for c in d["calls"]],
        evidence=d["evidence"],
        reference=d["reference"],
    )


def load_chain(out: Path) -> Chain:
    d = json.loads((out / "chain.json").read_text())
    return Chain(
        chain_id=d["chain_id"],
        repo=d["repo"],
        sha=d["sha"],
        seed=d["seed"],
        author_model=d["author_model"],
        prompt_version=d["prompt_version"],
        turns=[_turn(t) for t in d["turns"]],
    )
