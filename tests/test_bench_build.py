import importlib
import json
import re
import sys
from collections import Counter

import pytest

from bench.build import Deps, build_chain
from bench.callgraph import build_graph
from bench.prepare import Repo
from bench.walk import EVIDENCE_SCHEMA

N = 40
REPO = Repo("fake", "url", "tag", "sha0", "fpkg", "3.12")
CANDS = [f"fpkg.core.f{i}" for i in range(20)]


@pytest.fixture
def tree(tmp_path, monkeypatch):
    """fpkg.core: f0 -> f1 -> ... -> f39, one file, so walks can march along the chain."""
    monkeypatch.setattr(sys, "dont_write_bytecode", True)  # sources are rewritten within the same second
    base = tmp_path / "base"
    (base / "fpkg").mkdir(parents=True)
    (base / "fpkg" / "__init__.py").write_text("")
    (base / "fpkg" / "core.py").write_text("".join(
        f"def f{i}(x):\n    return {f'f{i + 1}(x) + 1' if i + 1 < N else 'x'}\n\n\n" for i in range(N)))
    return base


def _section(text, start, end):
    return text.split(start)[1].split(end)[0]


class Author:
    """Walk: expand the highest-numbered core symbol (else an `a`) until 3 are collected. Author: a module whose
    `a` calls every evidence symbol; `b` and `c` call `a`."""

    def __init__(self, leak=False, capped=None, reuse=True):
        self.n, self.leak, self.capped, self.reuse = 0, leak, capped, reuse

    def __call__(self, prompt, schema):
        if schema is EVIDENCE_SCHEMA:
            if _section(prompt, "## Symbols collected so far", "## Current position").count("\n- ") >= 3:
                return {"action": "stop", "reason": "r", "task_sketch": "s"}
            menu = _section(prompt, "## Menu", "## Your goal")
            core = re.findall(r"^(\d+)\. fpkg\.core\.f(\d+) ", menu, re.M)
            a = re.findall(r"^(\d+)\. fpkg\.m\d+\.a\d+ ", menu, re.M)  # `a` calls the core symbols
            choice = int(max(core, key=lambda m: int(m[1]))[0]) if core else int(a[0]) if a else 1
            return {"action": "expand", "choice": choice, "reason": "r"}
        self.n += 1
        k = self.n
        ev = re.findall(r"^### (\S+)$", _section(prompt, "## Evidence pack", "## Suggested direction"), re.M)
        if self.capped:  # odd attempts reach for the capped symbol, even ones avoid it
            ev = [e for e in ev if e != self.capped] + ([self.capped] if k % 2 else [])
        imports = "".join(f"from {e.rpartition('.')[0]} import {e.rpartition('.')[2]} as _e{i}\n" for i, e in enumerate(ev))
        body = " + ".join(f"_e{i}(x)" for i in range(len(ev))) if self.reuse else "x"
        sol = (f"{imports}\n\ndef a{k}(x):\n    return {body} + 1\n\n\ndef b{k}(x):\n    return a{k}(x) * 2\n\n\n"
               f"def c{k}(x):\n    return a{k}(x) - x\n")
        goal = "Use " + ", ".join(e.rpartition(".")[2] for e in ev) if self.leak else "Combine the helpers."
        return {"module_name": f"m{k}", "goal": goal,
                "functions": [{"name": f"{c}{k}", "signature": f"{c}{k}(x)", "returns": "int", "behavior": "b"}
                              for c in "abc"],
                "solution": sol, "calls": [f"{c}{k}({i})" for c in "abc" for i in range(3)], "read_targets": []}


def execute(workdir, module, call, timeout):
    """In-process stand-in for the container runner: fresh import of the package from `workdir`."""
    sys.path.insert(0, str(workdir))
    importlib.invalidate_caches()
    try:
        for m in [m for m in sys.modules if m == "fpkg" or m.startswith("fpkg.")]:
            del sys.modules[m]
        return 0, repr(eval(call, dict(vars(importlib.import_module(module)))))
    except Exception:
        return 1, ""
    finally:
        sys.path.remove(str(workdir))


def _build(tree, ask, run_tests=lambda w, ps: True, taken=None, counts=None):
    log = []
    taken = set() if taken is None else taken
    counts = Counter() if counts is None else counts
    chain = build_chain(REPO, "fake-0-0", 0, build_graph(tree, "fpkg"), CANDS, taken, counts,
                        Deps(ask, execute, run_tests, tree), log.append)
    return chain, log


def test_build_chain_five_turns(tree):
    taken, counts = {"fpkg.core.f19"}, Counter()
    chain, log = _build(tree, Author(), taken=taken, counts=counts)
    assert [t.index for t in chain.turns] == [1, 2, 3, 4, 5]
    assert taken == {"fpkg.core.f19", chain.turns[0].evidence[0]}
    used = set()
    for prev, t in zip(chain.turns, chain.turns[1:]):
        used |= set(prev.evidence) | {x.name for x in prev.targets}
        assert t.evidence[0].startswith(prev.module + ".")  # walk starts at the previous reference
        injected = t.evidence[-1]
        assert injected.startswith("fpkg.core.") and injected not in used
        assert any(x.kind == "self" for x in t.targets)
    assert all(len(t.calls) == 9 for t in chain.turns)
    assert sum(counts.values()) == len({x.name for t in chain.turns for x in t.targets if x.kind == "repo"})
    assert sorted(p.name for p in (tree / "fpkg").iterdir()) == ["__init__.py", "core.py"]  # pristine untouched


def test_regenerates_then_drops(tree):
    taken = set()
    chain, log = _build(tree, Author(leak=True), taken=taken)
    assert chain is None and taken == set()
    regen = [e for e in log if e["event"] == "regenerate"]
    assert [(e["turn"], e["walk"], e["attempt"]) for e in regen] == [(1, w, a) for w in (1, 2, 3) for a in (1, 2, 3)]
    assert all(e["reason"] == "leak" for e in regen)
    assert log[-1] == {"chain": "fake-0-0", "event": "drop", "turn": 1, "reason": "retries"}


def test_verify_failure_logs_what_the_reference_calls(tree):
    chain, log = _build(tree, Author(reuse=False))
    assert chain is None
    e = next(e for e in log if e.get("reason") == "no_repo_reuse")
    assert e["evidence"] and all(s.startswith("fpkg.core.") for s in e["evidence"])
    assert e["calls"] == [] and e["module"].startswith("fpkg.m") and "def a" in e["solution"]


def test_target_cap(tree):
    counts = Counter({"fpkg.core.f30": 2})
    chain, log = _build(tree, Author(capped="fpkg.core.f30"), counts=counts)
    assert all(x.name != "fpkg.core.f30" for t in chain.turns for x in t.targets)
    assert sum(e["reason"] == "target_cap" for e in log) == 5
    assert counts["fpkg.core.f30"] == 2


def test_audit_failure_drops(tree):
    chain, log = _build(tree, Author(), run_tests=lambda w, ps: len(ps) == 1)  # per-turn checks pass, audit fails
    assert chain is None
    assert log[-1] == {"chain": "fake-0-0", "event": "drop", "reason": "audit"}


def test_cli_saves_chain_and_logs(tree, tmp_path, monkeypatch):
    import bench.build as b
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "test")
    monkeypatch.setattr(b, "DATA", tmp_path / "data")
    monkeypatch.setattr(b, "load_repos", lambda: {"fake": REPO})
    monkeypatch.setattr(b, "_base_tree", lambda repo: tree)
    monkeypatch.setattr(b, "candidates", lambda graph, root, package: CANDS)  # fixture functions are too short
    monkeypatch.setattr(b, "real_deps", lambda repo, t, log: Deps(Author(), execute, lambda w, ps: True, t))
    b.main(["--repo", "fake", "--chains", "1", "--seed", "7", "--pilot"])
    out = tmp_path / "data" / "pilot" / "fake"
    assert sorted(p.name for p in (out / "fake-7-0").iterdir())[:3] == ["chain.json", "turn1_reference.py", "turn1_test.py"]
    assert json.loads((out / "build_log.jsonl").read_text().splitlines()[-1]) == {"chain": "fake-7-0", "event": "pass"}


def test_real_execute_bounds_each_call_and_gets_no_token(tmp_path, monkeypatch):
    """The container is faked by running its command locally, with a stand-in for coreutils `timeout`."""
    import subprocess
    import bench.build as b
    from bench.verify import run_calls
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "timeout").write_text(f"#!{sys.executable}\nimport subprocess, sys\ntry:\n"
                                  "    sys.exit(subprocess.run(sys.argv[2:], timeout=float(sys.argv[1])).returncode)\n"
                                  "except subprocess.TimeoutExpired:\n    sys.exit(124)\n")
    (bin_ / "python").write_text(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n')  # a symlink would lose the venv
    for f in ("timeout", "python"):
        (bin_ / f).chmod(0o755)
    seen = []

    def container(repo, workdir, outdir, cmd, *, timeout, **kw):
        seen.append((cmd, timeout, kw))
        cmd = [a.replace("/out/", f"{outdir}/") for a in cmd]
        return subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout,
                              env={"PATH": str(bin_), "PYTHONPATH": str(workdir)})

    monkeypatch.setattr(b, "run_in_container", container)
    work = tmp_path / "work"
    work.mkdir()
    (work / "mod.py").write_text("import time\n\ndef f():\n    return 1\n\ndef slow():\n    time.sleep(5)\n    return 2\n")
    deps = b.real_deps(REPO, work)
    assert run_calls(work, "mod", ["f()", "slow()"], "", deps.execute, timeout=1) == ["1", None]
    (work / "t_test.py").write_text("def test_ok():\n    assert True\n")
    assert deps.run_tests(work, [work / "t_test.py"])
    assert seen[1][0][:2] == ["timeout", "1"] and seen[1][1] == 1 + b.START_S
    assert all("with_token" not in kw and "with_agy" not in kw and kw["env"] == b.NO_INSTALL for _, _, kw in seen)


def test_every_later_turn_reuses_new_repo_code(tree):
    chain, _ = _build(tree, Author())
    seen = set()
    for t in chain.turns:
        repo = {x.name for x in t.targets if x.kind == "repo"}
        assert repo - seen
        seen |= {x.name for x in t.targets}


def test_turn_with_only_earlier_repo_code_is_rejected(tree):
    first = []

    class Repeat(Author):  # from turn 2 on, the reference calls only turn 1's repo symbols and the previous module
        def __call__(self, prompt, schema):
            r = super().__call__(prompt, schema)
            if schema is EVIDENCE_SCHEMA:
                return r
            if not first:
                first.extend(re.findall(r"from (fpkg\.core) import (f\d+)", r["solution"]))
                return r
            k = self.n
            imports = "".join(f"from {m} import {f} as _r{i}\n" for i, (m, f) in enumerate(first))
            body = " + ".join(f"_r{i}(x)" for i in range(len(first)))
            prev = re.search(r"from (fpkg\.m\d+) import (a\d+)", r["solution"])
            r["solution"] = (f"{imports}from {prev[1]} import {prev[2]} as _p\n\n\ndef a{k}(x):\n    return {body} + _p(x)\n\n\n"
                             f"def b{k}(x):\n    return a{k}(x) * 2\n\n\ndef c{k}(x):\n    return a{k}(x) - x\n")
            return r

    chain, log = _build(tree, Repeat())
    assert chain is None and any("no_new_target" in e.get("reason", "") for e in log)


def test_author_is_told_only_unused_repo_evidence(tree):
    prompts = []

    class Spy(Author):
        def __call__(self, prompt, schema):
            if schema is not EVIDENCE_SCHEMA:
                prompts.append(prompt)
            return super().__call__(prompt, schema)

    chain, _ = _build(tree, Spy())
    assert "Required new reuse" not in prompts[0]
    for t, p, prev in zip(chain.turns[1:], prompts[1:], chain.turns):
        listed = re.findall(r"^- (\S+)$", _section(p, "## Required new reuse", "## Package layout"), re.M)
        assert t.evidence[-1] in listed and not any(s.startswith(prev.module + ".") for s in listed)
