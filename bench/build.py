"""Build 5-turn task chains (spec §5.3-§5.5): walk, author, verify, write into the construction copy, audit.

CLI: python -m bench.build --repo <name> --chains N --seed S [--pilot]
"""
import argparse
import copy
import json
import random
import shutil
import tempfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from bench.author import place_module, render_requirement, write_turn
from bench.callgraph import Graph, add_module, build_graph, calls_in, candidates, neighbors
from bench.chain import Chain, Turn, save_chain
from bench.config import (VENDORED, AUTHOR_ATTEMPTS, AUTHOR_MODEL, DATA, HIDDEN_TEST_TIMEOUT_S, PROMPT_VERSION,
                          TURN_FUNCTIONS, WALK_TRIES)
from bench.env import require_token, run_in_container
from bench.llm import ask_json
from bench.prepare import Repo, load_repos
from bench.verify import RUNNER, audit, check_turn, ground_truth, run_calls, stub, targets_for, test_file
from bench.walk import inject, start_symbol, walk

TURNS = 5
TARGET_CAP = 2  # chains of a repo a symbol may be a reuse target in
START_S = 60  # container start + editable install: on the outer docker limit only; `timeout` bounds the command
NO_INSTALL = {"BENCH_NO_INSTALL": "1"}  # entrypoint skips the editable install: PYTHONPATH=/work suffices to run code


@dataclass
class Deps:
    ask: Callable[[str, dict], dict | None]
    execute: Callable[[Path, str, str, float], tuple[int, str]]  # see verify.run_calls
    run_tests: Callable[[Path, list[Path]], bool]  # see verify.audit
    tree: Path  # pristine prepared tree; each chain builds in its own construction copy of it


def _layout(tree: Path, package: str) -> str:
    root = tree / package
    return "\n".join(sorted(
        p.relative_to(tree).as_posix() + ("/" if p.is_dir() else "") for p in root.rglob("*")
        if len(p.relative_to(root).parts) <= 3 and "__pycache__" not in p.parts and (p.is_dir() or p.suffix == ".py")))


def _history(turns: list[Turn]) -> str:
    return "\n\n".join(f"### Round {t.index}\nRequirement:\n{t.requirement}\n\nReference module `{t.module}` "
                       f"({t.path}):\n{t.reference}" for t in turns)


def _verify(draft, module: str, path: str, work: Path, graph: Graph, deps: Deps, turns: list[Turn],
            evidence: list[str], counts: Counter, chain_targets: set[str], package: str):
    """((requirement, targets, kept calls), []) on a pass, else (None, reasons). Leaves the file only on a pass;
    an exception discards the whole construction copy, so it needs no cleanup."""
    file = work / path
    if file.exists():
        return None, ["overwrite"]
    earlier_modules = {t.module for t in turns}
    earlier = [f"{t.module}.{f.name}" for t in turns for f in t.functions]
    file.write_text(draft.solution)
    kept = ground_truth(work, module, draft.calls, draft.solution, deps.execute)
    stubs = {}
    for body in ("raise", "none"):
        file.write_text(stub(draft.solution, body))
        stubs[body] = run_calls(work, module, [c.code for c in kept], draft.solution, deps.execute)
    file.write_text(draft.solution)
    requirement = render_requirement(draft.goal, module, path, draft.functions)
    targets = targets_for(draft.solution, module, graph, earlier_modules, package)  # before add_module
    repo_evidence = [s for s in evidence if s not in earlier]
    why = check_turn(draft, kept, stubs, calls_in(draft.solution, module, graph=graph), repo_evidence, earlier,
                     requirement, [t.name for t in targets], [graph.nodes[t.name].path for t in targets])
    if turns and not any(t.kind == "repo" and t.name not in chain_targets for t in targets):
        why.append("no_new_target")  # only repo code earlier turns already reused
    if any(t.kind == "repo" and t.name not in chain_targets and counts[t.name] >= TARGET_CAP for t in targets):
        why.append("target_cap")
    if not why:
        with tempfile.TemporaryDirectory() as tmp:
            test = Path(tmp) / f"turn{len(turns) + 1}_test.py"
            test.write_text(test_file(module, kept, draft.solution))
            if not deps.run_tests(work, [test]):
                why.append("reference_fails")
    if why:
        file.unlink()
        return None, why
    return (requirement, targets, kept), []


def build_chain(repo: Repo, chain_id: str, seed: int, graph: Graph, cands: list[str], taken_starts: set[str],
                target_counts: Counter, deps: Deps, log: Callable[[dict], None]) -> Chain | None:
    """One chain, or None (logged) if a turn exhausts its retries or the audit fails. On success adds the
    turn-1 start to `taken_starts` and counts each repo target once in `target_counts`."""
    rng = random.Random(chain_id)
    graph = copy.deepcopy(graph)  # gains this chain's references
    turns: list[Turn] = []
    used: set[str] = set()  # evidence and targets of earlier turns
    tried: set[str] = set()  # turn-1 starts tried in this chain
    with tempfile.TemporaryDirectory(dir=deps.tree.parent) as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(deps.tree, work, symlinks=True)

        def source_of(name: str) -> str:
            n = graph.nodes[name]
            return "\n".join((work / n.path).read_text().splitlines()[n.start - 1:n.end])

        for k in range(1, TURNS + 1):
            history = _history(turns)
            earlier_nodes = {n for n in graph.nodes for t in turns if n.startswith(t.module + ".")}
            turn = None
            for w in range(1, WALK_TRIES + 1):
                entry = {"chain": chain_id, "turn": k, "walk": w}
                if turns:
                    starts = [s for s in (f"{turns[-1].module}.{f.name}" for f in turns[-1].functions)
                              if any(n not in earlier_nodes for n in neighbors(graph, s))]
                    if not starts:
                        log({**entry, "event": "regenerate", "reason": "no_start"})
                        break
                    start = rng.choice(starts)
                else:
                    try:
                        start = start_symbol(graph, cands, taken_starts | tried, rng)
                    except ValueError:
                        log({**entry, "event": "regenerate", "reason": "no_start"})
                        break
                    tried.add(start)
                pack = walk(graph, start, deps.ask, repo=repo.name, rng=rng, source_of=source_of, exclude=earlier_nodes,
                            round_ctx=f"Round {k} of {TURNS}" + (f"\n## Previous rounds\n{history}" if history else ""))
                if pack is None:
                    log({**entry, "event": "regenerate", "reason": "walk"})
                    continue
                if turns:
                    extra = inject(graph, pack, used | earlier_nodes, rng)  # a repo symbol no earlier turn used
                    if extra is None:
                        log({**entry, "event": "regenerate", "reason": "no_inject"})
                        continue
                    pack.symbols.append(extra)
                sources = {s: source_of(s) for s in pack.symbols}
                done = {x.name for t in turns for x in t.targets}  # see no_new_target
                new = [s for s in pack.symbols if s not in done and s not in earlier_nodes] if turns else []
                for a in range(1, AUTHOR_ATTEMPTS + 1):
                    draft = write_turn(pack, sources, _layout(work, repo.package), history, deps.ask, TURN_FUNCTIONS, new)
                    if draft is None:
                        log({**entry, "attempt": a, "event": "regenerate", "reason": "author"})
                        continue
                    module, path = place_module(repo.package, draft.module_name, graph.nodes[pack.symbols[0]].path)
                    chain_targets = {x.name for t in turns for x in t.targets}
                    got, why = _verify(draft, module, path, work, graph, deps, turns, pack.symbols, target_counts,
                                       chain_targets, repo.package)
                    if why:  # with what the reference calls in the package, to tell pipeline gaps from authoring
                        log({**entry, "attempt": a, "event": "regenerate", "reason": ",".join(why), "module": module,
                             "evidence": list(pack.symbols), "solution": draft.solution,
                             "calls": sorted(c for c in calls_in(draft.solution, module, graph=graph)
                                             if c.split(".")[0] == repo.package and not c.startswith(module + "."))})
                        continue
                    requirement, targets, kept = got
                    add_module(graph, draft.solution, module, path)
                    turn = Turn(k, module, path, draft.goal, draft.functions, requirement, targets,
                                draft.read_targets, kept, list(pack.symbols), draft.solution)
                    break
                if turn:
                    break
            if turn is None:
                log({"chain": chain_id, "event": "drop", "turn": k, "reason": "retries"})
                return None
            turns.append(turn)
            used |= set(turn.evidence) | {t.name for t in turn.targets}
    chain = Chain(chain_id, repo.name, repo.sha, seed, AUTHOR_MODEL, PROMPT_VERSION, turns)
    if not audit(chain, deps.tree, deps.run_tests):
        log({"chain": chain_id, "event": "drop", "reason": "audit"})
        return None
    taken_starts.add(turns[0].evidence[0])
    target_counts.update({t.name for turn in turns for t in turn.targets if t.kind == "repo"})
    return chain


# --- real dependencies (CLI only) ---

def _base_tree(repo: Repo) -> Path:
    """The image's prepared tree (/opt/repos/<repo>: pinned SHA, tests stripped), copied out once."""
    dest = DATA / "work" / repo.name / "base"
    if not dest.is_dir():
        dest.mkdir(parents=True)
        with tempfile.TemporaryDirectory() as out:
            r = run_in_container(repo.name, dest, Path(out), ["sh", "-c", f"cp -a /opt/repos/{repo.name}/. /work/"],
                                 timeout=1800)
        if r.returncode:
            shutil.rmtree(dest)
            raise RuntimeError(f"copying the prepared tree failed ({r.returncode}): {r.stderr[-2000:]}")
    return dest


def real_deps(repo: Repo, tree: Path, log: Callable[[dict], None] = lambda e: None) -> Deps:
    # shortcut: one container start per call and per test run; the pilot
    # measures the cost, switch to one long-lived container per chain if it dominates.
    def execute(workdir: Path, module: str, call: str, timeout: float) -> tuple[int, str]:
        with tempfile.TemporaryDirectory() as out:
            r = run_in_container(repo.name, workdir, Path(out), ["timeout", str(timeout), "python", RUNNER, module, call],
                                 timeout=timeout + START_S, env=NO_INSTALL)
        return r.returncode, r.stdout or ""

    def run_tests(workdir: Path, test_paths: list[Path]) -> bool:
        with tempfile.TemporaryDirectory() as out:
            for p in test_paths:
                shutil.copy(p, Path(out) / p.name)
            # cwd is /work and the entrypoint sets PYTHONPATH=/work, so the tests import the workdir's modules
            r = run_in_container(repo.name, workdir, Path(out),
                                 ["timeout", str(HIDDEN_TEST_TIMEOUT_S), "python", "-m", "pytest", "-q", "-p",
                                  "no:cacheprovider",
                                  *(f"/out/{p.name}" for p in test_paths)], timeout=HIDDEN_TEST_TIMEOUT_S + START_S,
                                 env=NO_INSTALL)
        return r.returncode == 0

    return Deps(lambda p, s: ask_json(p, s, log=log), execute, run_tests, tree)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m bench.build")
    ap.add_argument("--repo", required=True)
    ap.add_argument("--chains", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args(argv)
    require_token()
    repo = load_repos()[args.repo]
    root = DATA / ("pilot" if args.pilot else "chains") / repo.name
    root.mkdir(parents=True, exist_ok=True)
    tree = _base_tree(repo)
    graph = build_graph(tree, repo.package)
    graph.hidden = {q for q, n in graph.nodes.items() if any(n.path.startswith(d + "/") for d in VENDORED.get(repo.name, ()))}
    cands = candidates(graph, tree, repo.package)

    def log(entry: dict) -> None:
        with (root / "build_log.jsonl").open("a") as f:
            f.write(json.dumps(entry) + "\n")

    deps = real_deps(repo, tree, log)

    # shortcut: starts and target counts are not restored from chains already on disk; rebuild a repo from scratch.
    taken, counts, passed = set(), Counter(), 0
    for n in range(4 * args.chains):
        if passed == args.chains:
            break
        chain_id = f"{repo.name}-{args.seed}-{n}"
        chain = build_chain(repo, chain_id, args.seed, graph, cands, taken, counts, deps, log)
        if chain:
            save_chain(chain, root / chain_id, lambda t: test_file(t.module, t.calls, t.reference))
            log({"chain": chain_id, "event": "pass"})
            passed += 1
    print(f"{passed}/{args.chains} chains for {repo.name} in {n + 1} attempts")


if __name__ == "__main__":
    main()
