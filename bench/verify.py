"""Execution-based verification of generated turns, and ground-truth reuse targets."""
import ast
import re
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Literal

from bench.author import Draft, leaks
from bench.callgraph import Graph, calls_in, non_builtin
from bench.chain import Chain, Target, TestCall
from bench.config import CALL_TIMEOUT_S, MAX_BEHAVIOR_WORDS, MIN_CALLS, MIN_CALLS_PER_FUNCTION, NONE_FAIL_RATIO

REPR_CAP = 10_000  # keep in sync with callrunner.CAP
RUNNER = ".bench_callrunner.py"  # copied into the workdir: the container mounts only /work and /out
PRELUDE = ".bench_prelude.txt"  # keep in sync with callrunner.PRELUDE
_ADDRESS = re.compile(r" at 0x[0-9a-f]+")


def prelude(reference: str) -> str:
    """The reference's top-level imports, one per line: calls may name them (`pd.DataFrame()`), and a correct
    submission need not import them the same way."""
    return "".join(ast.unparse(n) + "\n" for n in ast.parse(reference).body
                   if isinstance(n, ast.Import) or (isinstance(n, ast.ImportFrom) and n.module != "__future__"))


def run_calls(workdir: Path, module: str, calls: list[str], reference: str,
              execute: Callable[[Path, str, str, float], tuple[int, str]],
              timeout: float = CALL_TIMEOUT_S) -> list[str | None]:
    """One repr per call, None on error or timeout. `execute(workdir, module, call, timeout)` must run
    `python RUNNER <module> <call>` with workdir as cwd and return (returncode, stdout)."""
    runner, imports = workdir / RUNNER, workdir / PRELUDE
    shutil.copy(Path(__file__).with_name("callrunner.py"), runner)
    imports.write_text(prelude(reference))
    try:
        out = []
        for call in calls:
            rc, stdout = execute(workdir, module, call, timeout)
            out.append(stdout if rc == 0 and stdout else None)  # a repr is never empty: "" means the call exited early
        return out
    finally:
        runner.unlink(missing_ok=True)
        imports.unlink(missing_ok=True)


def ground_truth(workdir: Path, module: str, calls: list[str], reference: str, execute,
                 timeout: float = CALL_TIMEOUT_S) -> list[TestCall]:
    a = run_calls(workdir, module, calls, reference, execute, timeout)
    b = run_calls(workdir, module, calls, reference, execute, timeout)
    return [TestCall(c, x) for c, x, y in zip(calls, a, b) if x is not None and x == y and not _ADDRESS.search(x)]


def stub(solution: str, body: Literal["raise", "none"]) -> str:
    """Top-level function bodies replaced; imports, signatures and module-level assignments kept."""
    new = ast.parse("raise NotImplementedError" if body == "raise" else "return None").body
    tree = ast.parse(solution)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            node.body = new
    return ast.unparse(ast.fix_missing_locations(tree)) + "\n"


def _calls_function(code: str, name: str) -> bool:
    try:
        return any(isinstance(n, ast.Name) and n.id == name for n in ast.walk(ast.parse(code, mode="eval")))
    except SyntaxError:
        return False


def _failed(results: list[str | None], kept: list[TestCall]) -> int:
    return sum(r is None or r != c.expected for r, c in zip(results, kept, strict=True))


def check_turn(draft: Draft, kept: list[TestCall], stub_results: dict[str, list[str | None]], reference_calls: set[str],
               evidence: list[str], earlier: list[str], requirement: str, leak_targets: list[str],
               leak_paths: list[str]) -> list[str]:
    """Reasons the turn is rejected; empty if it passes. `stub_results` has "raise" and "none" keys, aligned with `kept`."""
    why = []
    if len(kept) < MIN_CALLS or any(
            sum(_calls_function(c.code, f.name) for c in kept) < MIN_CALLS_PER_FUNCTION for f in draft.functions):
        why.append("coverage")
    if kept:
        if _failed(stub_results["raise"], kept) < len(kept):
            why.append("raise_stub_passed")
        if _failed(stub_results["none"], kept) / len(kept) < NONE_FAIL_RATIO:
            why.append("none_stub_passed")
    if not set(evidence) & reference_calls:
        why.append("no_repo_reuse")
    if earlier and not set(earlier) & reference_calls:
        why.append("no_self_reuse")
    if leaks(requirement, leak_targets, leak_paths):
        why.append("leak")
    if any(len(f.behavior.split()) > MAX_BEHAVIOR_WORDS for f in draft.functions):
        why.append("overspecified")
    return why


def targets_for(solution: str, module: str, graph: Graph, earlier_modules: set[str], package: str) -> list[Target]:
    """Ground-truth reuse targets. `graph` is the pristine graph plus earlier-turn references (via add_module)."""
    out = []
    for name in sorted(calls_in(solution, module, graph=graph)):
        if name not in graph.nodes or not name.startswith(package + "."):
            continue
        is_self = any(name.startswith(m + ".") for m in earlier_modules)
        out.append(Target(name, "self" if is_self else "repo", sorted(non_builtin(graph.edges.get(name, set())))))
    return out


def test_file(module: str, calls: list[TestCall], reference: str) -> str:
    lines = ["import importlib", "", f"_mod = importlib.import_module({module!r})",
             "_ns = {'__name__': '__bench_prelude__', '__package__': _mod.__package__}",
             f"for _line in {prelude(reference)!r}.splitlines():", "    try:", "        exec(_line, _ns)",
             "    except Exception:  # a failing import only fails the calls that need its name", "        pass", "",
             "", "def _run(call):", "    # same evaluation as callrunner.py: the reference's imports, then the module's namespace",
             f"    return repr(eval(call, {{**_ns, **vars(_mod)}}))[:{REPR_CAP}]", ""]
    for i, c in enumerate(calls):
        lines += ["", f"def test_call_{i}():", f"    assert _run({c.code!r}) == {c.expected!r}"]
    return "\n".join(lines) + "\n"


test_file.__test__ = False  # not a pytest test


def audit(chain: Chain, pristine: Path, run_tests: Callable[[Path, list[Path]], bool]) -> bool:
    """Fresh copy of the repo with every reference installed; `run_tests(workdir, test_paths)` must pass them all."""
    with tempfile.TemporaryDirectory() as tmp:
        work, tests = Path(tmp) / "work", Path(tmp) / "tests"
        shutil.copytree(pristine, work)
        tests.mkdir()
        paths = []
        for t in chain.turns:
            (work / t.path).parent.mkdir(parents=True, exist_ok=True)
            (work / t.path).write_text(t.reference)
            paths.append(tests / f"turn{t.index}_test.py")
            paths[-1].write_text(test_file(t.module, t.calls, t.reference))
        return run_tests(work, paths)
