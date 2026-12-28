# Reuse Benchmark Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the pipeline, harness and scorer for a 20-chain RepoReuse-style benchmark, and run the 2-chain pilot that gates the scored runs.

**Architecture:** A separate `bench/` package at the repo root (imports nothing from `slopgate`). The host-side code drives Docker containers: authoring calls, agent sessions and test runs all happen inside one image, so nothing from the host's `~/.claude` leaks in. Construction writes chains to `bench/data/chains/`; the harness writes per-turn records to `bench/data/runs/`; the scorer and analysis read only those.

**Tech Stack:** Python 3.12, stdlib only (`ast`, `subprocess`, `json`, `random`, `math`, `tomllib`), pytest, Docker, Claude Code CLI, `agy`.

**Spec:** `docs/superpowers/specs/2026-11-26-reuse-benchmark-design.md`

**Scope:** code plus the pilot (spec §10 steps 1–5). Building all 20 chains and the 300 scored sessions (§10 steps 6–8) are operations run with this code after the pilot's size check; they need no new code beyond fixes the pilot forces.

## Global Constraints

- `bench/` never imports `slopgate`; slopgate is only invoked as the installed CLI inside the container, frozen at the commit in `bench/repos.toml` (`b7f97cb` unless re-recorded).
- Models: author `claude-opus-5-5`, agent `claude-sonnet-5-5`. Constants `AUTHOR_MODEL`, `AGENT_MODEL` in `bench/config.py`.
- Every `claude -p` call runs inside the container with `--setting-sources project --strict-mcp-config --disable-slash-commands --no-session-persistence`. Never `--bare` (it skips hooks).
- Walk: `LO = 3`, `HI = 5`, `MAX_HOPS = 10`, `MENU_SIZE = 12`, 3 walk tries per turn.
- Turn: 3 functions; 8–14 calls requested; keep ≥ 8 calls with ≥ 2 per function; 60 s per call; 3 authoring attempts per turn, then a new walk, then drop the chain.
- Empty implementations: all-`raise NotImplementedError` must fail every call; all-`return None` must fail ≥ 75% of calls.
- Agent turn: 20 min wall clock; hidden tests run from a temp dir with a 600 s timeout; no retries except usage-limit failures.
- Re-implementation: submission does not call f but calls ≥ 80% of f's non-builtin callees; only f with ≥ 3 such callees; f's callees always from the reference version.
- Analysis: primary A vs C exact McNemar, two-sided, α = 0.05; B vs C secondary with Holm; bootstrap 10,000 resamples over chains; non-inferiority margin −10 percentage points on C − A turn resolve rate.
- Prompts: RepoReuse Appendix B text verbatim except placeholders, credited in `bench/prompts/PROMPTS.md` (CC BY 4.0, arXiv:2609.35357).
- Tests for `bench/` go in `tests/test_bench_*.py`; add `pythonpath = ["."]` to `[tool.pytest.ini_options]` so `import bench` works. Unit tests never call Docker, Claude or the network: every outside call goes through an injectable function.
- Commit messages short, conventional, no tool or assistant names.
- Public files name no private repos; only public libraries and `predictive-scaling`.

## Review Focus

1. A submission that is missing, empty, or has a syntax error: every call fails, reuse is 0 for every target, and the scorer does not raise (Task 10).
2. A usage-limit failure mid-chain: the turn is rerun from the workspace as it was before that turn, not from the half-edited one (Task 9).
3. A generated call that hangs, prints megabytes, or returns an object whose `repr` contains a memory address: killed at 60 s or dropped as unstable, never kept as ground truth (Task 7).
4. A requirement that leaks a target through a module path or an attribute form (`obj._infer_freq`), while a target name that is only a substring of an ordinary word (`order` in `reorder`) is not a leak (Task 6).
5. The harness restarted after a crash: completed turns are skipped, the interrupted turn is redone from its pre-turn snapshot, records are never half-written (Task 9).

---

### Task 1: Package skeleton and chain data types

**Files:**
- Create: `bench/__init__.py`, `bench/config.py`, `bench/chain.py`
- Modify: `pyproject.toml` (pytest `pythonpath`), `.gitignore` (add `bench/data/runs/`, `bench/data/cache/`, `bench/data/repos/`, `bench/data/work/`)
- Test: `tests/test_bench_chain.py`

**Interfaces:**
- Produces, in `bench/chain.py` (all `@dataclass`, JSON via `dataclasses.asdict`):
  - `FunctionSpec(name: str, signature: str, returns: str, behavior: str)`
  - `TestCall(code: str, expected: str)` — `expected` is a real `repr`
  - `ReadTarget(path: str, start: int, end: int, why: str)`
  - `Target(name: str, kind: Literal["repo", "self"], callees: list[str])` — `name` is a dotted full name (`seaborn._core.rules.categorical_order`, methods `pkg.mod.Class.meth`); `callees` are the reference version's non-builtin callees as dotted names
  - `Turn(index: int, module: str, path: str, goal: str, functions: list[FunctionSpec], requirement: str, targets: list[Target], read_targets: list[ReadTarget], calls: list[TestCall], evidence: list[str], reference: str)`
  - `Chain(chain_id: str, repo: str, sha: str, seed: int, author_model: str, prompt_version: int, turns: list[Turn])`
  - `save_chain(chain: Chain, out: Path, test_text: Callable[[Turn], str]) -> None` writes `out/chain.json`, `out/turn{k}_reference.py`, `out/turn{k}_test.py` (Task 8 passes `bench.verify.test_file`; Task 1's tests pass a lambda)
  - `load_chain(out: Path) -> Chain`
- `bench/config.py`: `AUTHOR_MODEL = "claude-opus-5-5"`, `AGENT_MODEL = "claude-sonnet-5-5"`, `PROMPT_VERSION = 1`, `DATA = Path(__file__).parent / "data"`, plus the walk/turn constants from Global Constraints.

- [ ] **Step 1: Write the failing test** `test_chain_round_trip`: build a `Chain` with 2 turns (one repo and one self target, 2 calls each), `save_chain` to `tmp_path`, `load_chain` back, assert equal; assert `turn1_reference.py` exists with the reference text. `test_targets_split`: `[t.name for t in turn.targets if t.kind == "self"]` survives the round trip in order.
- [ ] **Step 2: Run** `pytest tests/test_bench_chain.py -v` — FAIL (no module `bench`).
- [ ] **Step 3: Implement** the types, `save_chain`, `load_chain`, config, pytest `pythonpath`, `.gitignore` lines. Nested dataclasses are rebuilt explicitly in `load_chain` (no third-party serializer).
- [ ] **Step 4: Run** `pytest tests/test_bench_chain.py -v` — PASS; `pytest -q` — whole suite still passes.
- [ ] **Step 5: Commit** `git add bench pyproject.toml .gitignore tests/test_bench_chain.py && git commit -m "feat: benchmark chain types"`

### Task 2: Call graph

**Files:**
- Create: `bench/callgraph.py`
- Test: `tests/test_bench_callgraph.py`

**Interfaces:**
- Consumes: nothing.
- Produces:
  - `Node(name: str, path: str, start: int, end: int, signature: str, doc: str, n_stmts: int)` — `name` dotted full name; `doc` first 300 chars
  - `Graph(nodes: dict[str, Node], edges: dict[str, set[str]])` — edges hold dotted names of first-party *and* external callees (`numpy.asarray`); builtins never appear
  - `build_graph(root: Path, package: str) -> Graph`
  - `add_module(graph: Graph, source: str, module: str, path: str) -> None` — adds a constructed module's nodes and edges in place
  - `calls_in(source: str, module: str) -> set[str]` — dotted names called anywhere in `source`, resolved as in the spec §5.2 (aliases, `from x import y`, `import x as z`, `self.m`/`cls.m` to the enclosing class and its first-party bases, `super().m`); unresolved calls dropped; relative imports resolved against `module`
  - `non_builtin(names: set[str]) -> set[str]` — drops anything in `builtins`
  - `candidates(graph: Graph, root: Path, package: str) -> list[str]` — sorted; spec §5.2 rule: not under a test dir, not dunder, `n_stmts >= 5`, internal (a path segment or the name starts with `_`, or the defining module is not re-exported from the package's top-level `__init__`/`__all__`)
  - `neighbors(graph: Graph, name: str) -> list[str]` — first-party callers, callees, then same-module siblings, deduped, in that order, capped at `MENU_SIZE`
- Calls inside nested functions count for the enclosing top-level function; decorators' calls do not count; `from m import *` resolves a bare name to `m.name` only if `m` is first-party and defines it. Document each in the module docstring.

- [ ] **Step 1: Write the failing tests** on a fixture package written into `tmp_path` (`pkg/__init__.py` exporting `public`, `pkg/_core.py` with `_helper`, `Base.run`, `Child(Base).go` calling `self.run()` and `super().run()`, `pkg/util.py` doing `from ._core import _helper as h` and `import numpy as np` then calling `h()` and `np.asarray(x)` and `len(x)`):
  - `test_alias_and_relative_import`: `calls_in(util_src, "pkg.util") == {"pkg._core._helper", "numpy.asarray"}` (no `len`).
  - `test_self_and_super`: edges of `pkg._core.Child.go` contain `pkg._core.Base.run`.
  - `test_candidates_internal_only`: `pkg._core._helper` in candidates (if ≥ 5 stmts in the fixture), `pkg.public` not, nothing from `tests/`.
  - `test_neighbors_capped`: a node with 20 callees returns 12.
  - `test_add_module`: after `add_module` of a new `pkg/new.py` calling `_helper`, its node exists and has that edge.
  - `test_syntax_error_file_skipped`: a file that does not parse is skipped, others still indexed.
- [ ] **Step 2: Run** `pytest tests/test_bench_callgraph.py -v` — FAIL.
- [ ] **Step 3: Implement** with stdlib `ast` only; nothing imported or executed.
- [ ] **Step 4: Run** the tests — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark call graph"`

### Task 3: Workspace preparation

**Files:**
- Create: `bench/prepare.py`, `bench/repos.toml`
- Test: `tests/test_bench_prepare.py`

**Interfaces:**
- Produces:
  - `strip_tests(tree: Path) -> list[Path]` — deletes `test_*.py`, `*_test.py`, `conftest.py`, any directory named `tests`, `.pytest_cache`, `.hypothesis`; returns removed paths sorted. Directories named `testing` are kept (often public API, e.g. `xarray.testing`).
  - `fresh_repo(tree: Path) -> None` — removes `.git`, runs `git init -b main`, commits everything once as `bench <bench@local>` with message `prepared`.
  - `prepare(src: Path, dst: Path, import_check: Callable[[Path], bool]) -> list[Path]` — copies `src` to `dst` (without `.git`), strips, makes the fresh repo, raises `RuntimeError("package no longer imports")` if `import_check(dst)` is false.
  - `load_repos() -> dict[str, Repo]` with `Repo(name, url, tag, sha, package, python)` from `bench/repos.toml`.
- `bench/repos.toml`: one table per repo (`seaborn`, `xarray`, `sympy`, `sphinx`) with `url`, `tag`, `sha`, `package`, `python = "3.12"`, plus a top-level `slopgate_sha = "b7f97cb"`. Tag = the newest release tag at implementation time that installs on Python 3.12; record its full SHA.

- [ ] **Step 1: Write the failing tests**: `test_strip_tests` on a tree with `pkg/tests/test_a.py`, `pkg/conftest.py`, `pkg/foo_test.py`, `pkg/testing/__init__.py`, `pkg/core.py` — after strip only `pkg/testing/__init__.py` and `pkg/core.py` remain. `test_fresh_repo_single_commit`: `git rev-list --count HEAD` is `1` and old history is gone. `test_prepare_raises_when_import_breaks`: `import_check=lambda p: False` raises `RuntimeError`.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement**, and fill `repos.toml` with real tags and SHAs (`git ls-remote --tags <url>`).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark workspace preparation"`

### Task 4: Docker image and container runner

**Files:**
- Create: `bench/docker/Dockerfile`, `bench/docker/entrypoint.sh`, `bench/env.py`
- Test: `tests/test_bench_env.py`

**Interfaces:**
- Consumes: `load_repos()` (Task 3).
- Produces:
  - `docker_args(repo: str, workdir: Path, outdir: Path, env: dict[str, str], cmd: list[str]) -> list[str]` — the full `docker run --rm` argument list: image `slopgate-bench:<slopgate_sha>`, `-v <workdir>:/work`, `-v <outdir>:/out`, `-v <agy_config>:<container agy config path>:ro`, `-e` for each env var, `-e VIRTUAL_ENV=/opt/venvs/<repo>`, `-w /work`. Never mounts the host home.
  - `run_in_container(repo, workdir, outdir, cmd, *, timeout: float, env: dict | None = None, runner=subprocess.run) -> subprocess.CompletedProcess` — adds `CLAUDE_CODE_OAUTH_TOKEN` from the host environment; on timeout kills the container by name and returns a result with `returncode = -9`.
  - `build_image() -> None` (CLI `python -m bench.env build`) and `warm_cache(repo: str) -> Path` (runs `slopgate install /work` on a copy of the prepared tree, saves `/work/.git/slopgate/` to `bench/data/cache/<repo>/`).
- Image: Python 3.12; per repo a venv at `/opt/venvs/<repo>` with the repo's own dev requirements and `pip freeze` saved to `/opt/venvs/<repo>.freeze.txt`; prepared trees at `/opt/repos/<repo>` (built by running `bench.prepare` inside the image); slopgate at `slopgate_sha` in `/opt/slopgate` with `slopgate` on `PATH`; the fastembed model pre-downloaded; Claude Code at a pinned version; `agy`; `bubblewrap` installed. Entrypoint: `pip install -e /work --no-deps -q` into `$VIRTUAL_ENV` when `/work` holds a package, then `exec "$@"`.
- The agy config location: find it from `agy`'s docs/help during this task and record it as `AGY_CONFIG` in `bench/config.py` (host path from env `BENCH_AGY_CONFIG`).

- [ ] **Step 1: Write the failing tests** (no Docker): `test_docker_args_mounts_only_work_and_out`: the mounts are exactly `/work`, `/out` and the read-only agy config, and no argument contains the host home path except the agy config source. `test_timeout_returns_minus_nine`: a fake runner raising `subprocess.TimeoutExpired` gives `returncode == -9` and a recorded kill call.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement** `env.py`, Dockerfile, entrypoint.
- [ ] **Step 4: Verify** unit tests PASS, then for real: `python -m bench.env build` succeeds; for each repo `run_in_container(repo, <copy of prepared tree>, ..., ["python", "-c", "import <package>, sys; print(<package>.__file__)"])` prints a path under `/work`; `run_in_container(..., ["claude", "-p", "say ok", "--model", "claude-sonnet-5-5"])` answers; `["touch", "/etc/x", "/root/x"]` cannot reach the host; `warm_cache("seaborn")` writes `bench/data/cache/seaborn/embeddings.json`.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark container"`

### Task 5: Author calls and the evidence walk

**Files:**
- Create: `bench/llm.py`, `bench/walk.py`, `bench/prompts/evidence.txt`, `bench/prompts/author.txt`, `bench/prompts/delivery.txt`, `bench/prompts/interface_note.txt`, `bench/prompts/PROMPTS.md`
- Test: `tests/test_bench_walk.py`

**Interfaces:**
- Consumes: `Graph`, `neighbors`, `candidates` (Task 2); `run_in_container` (Task 4).
- Produces:
  - `ask_json(prompt: str, schema: dict, *, model: str = AUTHOR_MODEL, call=None) -> dict | None` — runs `claude -p` with `--output-format json --json-schema` (and the Global Constraints flags) inside the container in an empty workdir; returns the structured output, or `None` on error or schema failure. `call` overrides the container call for tests.
  - `Pack(symbols: list[str], sketch: str)`
  - `walk(graph: Graph, start: str, ask: Callable[[str, dict], dict | None], *, repo: str, round_ctx: str, rng: random.Random) -> Pack | None` — follows `evidence.txt`; menu from `neighbors`, excluding collected symbols; stops on `"stop"`, on `HI` symbols, or after `MAX_HOPS`; returns `None` if fewer than `LO` symbols, an invalid menu choice, or a `None` reply.
  - `inject(graph: Graph, pack: Pack, used: set[str], rng: random.Random) -> str | None` — a first-party neighbor of a pack symbol, not in `used` and not already in the pack; `None` if there is none.
  - `start_symbol(graph, cands: list[str], taken: set[str], rng) -> str` — a candidate not in `taken`.
- Prompt files: copy the B.1 and B.2 texts from `.superpowers/reporeuse/paper-appendix.md` exactly, replacing only placeholders with `str.format` names (`{repo_name}`, `{round_ctx}`, `{collected}`, `{current_block}`, `{menu}`, `{lo}`, `{hi}`, `{nfun}`, `{workdir}`, `{requirement}`, `{submit_to}`, `{module}`). `PROMPTS.md` gives the source, license and the list of placeholder edits.

- [ ] **Step 1: Write the failing tests** with a fake `ask` and the Task 2 fixture graph:
  - `test_walk_collects_until_stop`: replies expand, expand, stop → `Pack` of 3 symbols with the stop's sketch.
  - `test_walk_too_few_is_none`: an immediate stop after the start → `None`.
  - `test_walk_caps_at_hi`: always-expand replies → exactly 5 symbols.
  - `test_walk_bad_choice_is_none`: choice out of menu range → `None`.
  - `test_menu_excludes_collected`: the prompt passed to `ask` on hop 2 does not list hop 1's symbol in the menu.
  - `test_inject_skips_used`: with every neighbor in `used` → `None`.
  - `test_prompt_files_have_placeholders`: each prompt file formats with its placeholder set and has no stray `{` `}` left besides the JSON example's doubled braces.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark evidence walk"`

### Task 6: Writing a turn and the requirement

**Files:**
- Create: `bench/author.py`
- Test: `tests/test_bench_author.py`

**Interfaces:**
- Consumes: `ask_json`, `Pack` (Task 5); `FunctionSpec`, `ReadTarget` (Task 1).
- Produces:
  - `Draft(module_name: str, goal: str, functions: list[FunctionSpec], solution: str, calls: list[str], read_targets: list[ReadTarget])`
  - `AUTHOR_SCHEMA: dict` — JSON schema for the six blocks of `author.txt`
  - `write_turn(pack: Pack, sources: dict[str, str], layout: str, history: str, ask, nfun: int = 3) -> Draft | None` — `None` if the reply is missing, the function names in `solution` do not match `functions` exactly, or the count is not `nfun`.
  - `place_module(package: str, module_name: str, near: str) -> tuple[str, str]` — dotted module and relative path in the same package directory as the module of `near` (the first evidence symbol); raises `FileExistsError` if the path exists (checked by the caller against the tree).
  - `render_requirement(goal: str, module: str, path: str, functions: list[FunctionSpec]) -> str` — spec §5.4 / A.3 format: behavior, then exact file path and import name, then per function signature, behavior, return contract.
  - `leaks(text: str, targets: list[str], paths: list[str]) -> list[str]` — every target whose last dotted part appears as a whole identifier (regex `(?<![A-Za-z0-9_])name(?![A-Za-z0-9_])`), whose full dotted name appears, or whose file path appears; empty list means clean.
- `layout` = package directory tree to depth 3; `history` = earlier turns' requirements plus reference modules.

- [ ] **Step 1: Write the failing tests**:
  - `test_render_requirement_format`: contains the path, the import name, and each function's signature/behavior/returns in order.
  - `test_leak_attribute_form`: `leaks("call obj._infer_freq(x)", ["pkg.m._infer_freq"], [])` → `["pkg.m._infer_freq"]`.
  - `test_leak_path`: a requirement naming `pkg/_core/rules.py` leaks a target in that file.
  - `test_no_leak_on_substring`: `leaks("reorder the rows", ["pkg.m.order"], [])` → `[]`.
  - `test_write_turn_rejects_name_mismatch`: a reply whose `solution` defines `foo` while `functions` lists `bar` → `None`.
  - `test_place_module_next_to_evidence`: `place_module("seaborn", "color_mapping", "seaborn._core.rules.categorical_order")` → `("seaborn._core.color_mapping", "seaborn/_core/color_mapping.py")`.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark turn authoring"`

### Task 7: Verification and the hidden test file

**Files:**
- Create: `bench/verify.py`, `bench/callrunner.py` (the script executed inside the container)
- Test: `tests/test_bench_verify.py`

**Interfaces:**
- Consumes: `calls_in`, `non_builtin` (Task 2); `run_in_container` (Task 4); `Draft` (Task 6); `TestCall`, `Target` (Task 1).
- Produces:
  - `run_calls(workdir: Path, module: str, calls: list[str], execute) -> list[str | None]` — one `repr` per call or `None` for error/timeout; `execute` runs `python bench/callrunner.py <module> <call>` per call with a 60 s timeout (in the container in real use, a local subprocess in tests). `callrunner.py` evaluates the call in a copy of `vars(module)`, prints `repr` capped at 10,000 chars, and exits nonzero on exception.
  - `ground_truth(workdir, module, calls, execute) -> list[TestCall]` — runs twice; keeps calls with equal non-`None` reprs that do not match `r" at 0x[0-9a-f]+"`.
  - `stub(solution: str, body: Literal["raise", "none"]) -> str` — same imports and signatures, bodies replaced.
  - `check_turn(draft, kept: list[TestCall], stub_results: dict[str, list[str | None]], reference_calls: set[str], evidence: list[str], earlier: list[str], requirement: str, leak_targets: list[str], leak_paths: list[str]) -> list[str]` — reasons, empty if the turn passes; codes: `coverage`, `raise_stub_passed`, `none_stub_passed`, `no_repo_reuse`, `no_self_reuse`, `leak`.
  - `targets_for(solution: str, module: str, graph: Graph, earlier_modules: set[str], package: str) -> list[Target]` — repo targets are first-party callees present in the pristine graph, self targets those in `earlier_modules`; `callees` from the reference version via `non_builtin(graph.edges[...])` (self targets: from the earlier reference added with `add_module`).
  - `test_file(module: str, calls: list[TestCall]) -> str` — pytest source, one `test_call_<i>` per call asserting `repr(<call>) == <expected>`, evaluated in the module namespace like `callrunner.py`.
  - `audit(chain: Chain, pristine: Path, run_tests) -> bool` — fresh copy, all 5 references installed at their paths, all 5 test files pass.

- [ ] **Step 1: Write the failing tests** (local subprocess `execute`, a tiny module in `tmp_path`):
  - `test_ground_truth_drops_errors_and_addresses`: calls `f(1)`, `f("x")` (raises), `object()` → only `f(1)` kept.
  - `test_ground_truth_drops_unstable`: a call returning `random.random()` is dropped.
  - `test_hanging_call_times_out`: `time.sleep(999)` with a 1 s override → `None` within 5 s.
  - `test_huge_output_capped`: `"x" * 10**7` → repr length ≤ 10,000, kept only if stable (it is).
  - `test_check_turn_coverage`: 7 kept calls → `["coverage"]`; 8 calls but one function has 1 → `["coverage"]`.
  - `test_check_turn_none_stub`: none-stub fails only 50% → contains `none_stub_passed`.
  - `test_check_turn_self_reuse_from_turn2`: turn 2 reference calling no earlier function → contains `no_self_reuse`; turn 1 never does.
  - `test_targets_split_and_callees`: repo vs self split, callees come from the reference graph entry.
  - `test_test_file_runs`: the generated file passes against the module and fails against its raise-stub (run pytest in a subprocess).
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark turn verification"`

### Task 8: Chain builder

**Files:**
- Create: `bench/build.py`
- Test: `tests/test_bench_build.py`

**Interfaces:**
- Consumes: Tasks 1–7.
- Produces:
  - `build_chain(repo: Repo, chain_id: str, seed: int, graph: Graph, cands: list[str], taken_starts: set[str], target_counts: Counter, deps: Deps, log: Callable[[dict], None]) -> Chain | None` — spec §5.3–§5.5: turn 1 from `start_symbol`; turns 2–5 start at the previous reference module's functions and `inject` one symbol; up to 3 walk tries, 3 authoring attempts per walk; on pass writes the reference into the construction copy and `add_module`s it; skips packs whose targets would push any symbol's `target_counts` above 2; `None` if any turn exhausts its retries or the audit fails.
  - `Deps` dataclass bundling the injectable outside calls: `ask`, `execute`, `run_tests`, `tree: Path` (construction copy).
  - CLI `python -m bench.build --repo <name> --chains N --seed S [--pilot]`: builds until N chains pass or 4N attempts, saving each to `bench/data/chains/<repo>/<chain_id>/` (`--pilot` → `bench/data/pilot/...`), appending every regeneration and drop with its reason to `build_log.jsonl`.
- `chain_id` = `<repo>-<seed>-<n>`.

- [ ] **Step 1: Write the failing tests** with all-fake `Deps` on the fixture package:
  - `test_build_chain_five_turns`: scripted fakes that always pass → a `Chain` with 5 turns, each later turn's `evidence` includes one injected symbol, and `taken_starts` grew by one.
  - `test_regenerates_then_drops`: an `ask` whose author replies always leak → `None`, and the log has 3 attempts × 3 walks for turn 1, each with reason `leak`.
  - `test_target_cap`: with `target_counts[x] == 2`, no new turn has `x` as a target.
  - `test_audit_failure_drops`: `run_tests` failing in the audit → `None`, logged `audit`.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark chain builder"`

### Task 9: Agent harness

**Files:**
- Create: `bench/run.py`
- Test: `tests/test_bench_run.py`

**Interfaces:**
- Consumes: `Chain`, `Turn` (Task 1); `run_in_container`, warm cache (Task 4); `test_file` (Task 7); prompt files (Task 5).
- Produces:
  - `SETUPS = ("A", "B", "C")`
  - `interface_note(earlier: list[Turn]) -> str` — B.2 interface note from the *requirement specs* of earlier turns (module; per function signature, returns, behavior); `""` for turn 1.
  - `render_prompt(chain: Chain, k: int, setup: str) -> str` — `delivery.txt` with the requirement; setup B appends `interface_note`; A and C never do.
  - `setup_workspace(chain: Chain, setup: str, work: Path) -> None` — copy of the prepared tree; setup C also gets the repo's warm cache into `.git/slopgate/` and the `.claude/settings.json` that `slopgate install` writes; A and B get no `.claude/` at all.
  - `run_turn(chain, k, setup, work: Path, out: Path, launch) -> dict` — snapshot `work` to `out/../pre_turn<k>.tar` first; run `claude -p <prompt> --model AGENT_MODEL --output-format stream-json --verbose --permission-mode bypassPermissions` plus the Global Constraints flags with a 1,200 s timeout; save `transcript.jsonl`, `result.json` (exit code, wall time, turns, tokens, and the versions spec §11 requires: slopgate SHA, `agy --version`, `claude --version`, model ID, repo SHA, prompt version), `submission.py` (or nothing), `diff.patch`; commit the workspace; copy the hidden test into a temp dir, run it with a 600 s timeout, save `tests.json` (per call pass/fail/error); setup C: save `slopgate.json` (Step 3); write `done.json` last.
  - `is_usage_limit(result: dict, transcript: list[dict]) -> bool` — true when the final result is an error whose text mentions a usage or rate limit.
  - CLI `python -m bench.run --chains <dir> --setups A,B,C [--pilot]` — order: for each chain, for each setup, turns 1–5 (spec §10 step 7). A turn with `done.json` is skipped. A turn without it is restored from `pre_turn<k>.tar` and rerun. On usage limit: restore, sleep 30 min, retry the same turn, indefinitely, logging each pause.
- `slopgate.json`: before writing the parser, run one setup C turn on the pilot chain and inspect what slopgate leaves (`.git/slopgate/rounds.json` and the Stop-hook block reasons in the stream-json transcript); then record per block: round, check kind, new function, existing function named, hook duration, and whether the summary said "running unsandboxed".

- [ ] **Step 1: Write the failing tests** (fake `launch`):
  - `test_prompt_setups`: B's turn-3 prompt contains turn 1 and 2 signatures; A's and C's do not; turn-1 prompts are identical across setups.
  - `test_workspace_setups`: A and B have no `.claude/`; C has `.claude/settings.json` and `.git/slopgate/embeddings.json`.
  - `test_usage_limit_reruns_from_snapshot`: a fake launch that edits a file then reports a usage limit, then succeeds → the second launch sees the pre-turn file contents, and one result is recorded.
  - `test_resume_skips_done_turns`: with `done.json` for turns 1–2, only turns 3–5 launch.
  - `test_missing_submission_recorded`: launch writes nothing → `submission.py` absent, `tests.json` all fail, `done.json` written.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement** (the `slopgate.json` parser after the inspection run in Task 12 step 2; until then the test for it is the field list above on a recorded sample).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark agent harness"`

### Task 10: Scorer

**Files:**
- Create: `bench/score.py`
- Test: `tests/test_bench_score.py`

**Interfaces:**
- Consumes: `calls_in`, `non_builtin` (Task 2); `Chain`, `Target` (Task 1); records from Task 9.
- Produces:
  - `called(submission: str | None, module: str) -> set[str]` — `calls_in` on the submission; empty set for `None` or a syntax error.
  - `reimplemented(target: Target, calls: set[str]) -> bool` — the Global Constraints rule.
  - `TurnScore(chain_id, setup, turn, reuse_repo: float | None, reuse_self: float | None, reimplemented: list[str], pass_rate: float, resolved: bool, recall: float | None, modified_existing: int, missing: bool, wall_s: float, tokens: int)` — `None` reuse when the turn has no targets of that kind.
  - `score_turn(chain: Chain, k: int, setup: str, rec: Path) -> TurnScore`
  - `duplicated_by_turn(scores: list[TurnScore]) -> list[bool]` — cumulative over turns 1–5.
  - `recall(transcript: list[dict], read_targets: list[ReadTarget]) -> float` — share of read targets whose file was opened by a Read call covering any of its lines, or named in a `cat`/`sed`/`grep`/`head` Bash command (file-level fallback, documented).
  - `mechanism(chain, setup_c_recs) -> list[dict]` — per slopgate block: turn, existing function named, `fixed` (final submission calls it), `justified` (spec §8.3); plus one row per setup C re-implementation slopgate never flagged (`kind: "missed"`). Grouping missed ones by cause (below cutoff, judge said distinct, filtered, round limit) is done by hand in the write-up from slopgate's state files; the scorer only lists them.
  - CLI `python -m bench.score --chains <dir> --runs <dir>` writes `bench/data/results/scores.jsonl` and `mechanism.jsonl`.

- [ ] **Step 1: Write the failing tests**:
  - `test_missing_and_broken_submission`: `None` and `"def ("` → empty calls, reuse 0.0 for each kind with targets, no exception.
  - `test_reimplemented_80_percent`: target callees `{a,b,c,d,e}`; calls `{a,b,c,d}` → True; `{a,b,c}` → False; calls including the target itself → False.
  - `test_reimplemented_needs_three_callees`: callees `{a,b}` fully called → False.
  - `test_self_target_called_by_import`: submission `from seaborn._core.color_mapping import color_lookup; color_lookup(d)` counts the self target `seaborn._core.color_mapping.color_lookup` as reused.
  - `test_duplicated_by_turn_cumulative`: re-implementation only at turn 2 → `[False, True, True, True, True]`.
  - `test_recall_file_level`: a Bash `grep -n x pkg/_core/rules.py` covers a read target in that file.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark scorer"`

### Task 11: Analysis

**Files:**
- Create: `bench/analyze.py`
- Test: `tests/test_bench_analyze.py`

**Interfaces:**
- Consumes: `scores.jsonl`, `mechanism.jsonl` (Task 10).
- Produces:
  - `mcnemar_exact(b: int, c: int) -> float` — two-sided exact p from the binomial on discordant pairs (`math.comb`), `1.0` when `b + c == 0`.
  - `bootstrap_ci(per_chain: dict[str, float], stat=mean, n: int = 10_000, seed: int = 0) -> tuple[float, float]` — 95% percentile interval, resampling chains.
  - `paired_diff_ci(x: dict[str, float], y: dict[str, float], ...) -> tuple[float, float, float]` — mean of `y - x` over shared chains and its interval.
  - `holm(pvals: dict[str, float]) -> dict[str, float]`
  - `noninferior(lower: float, margin: float = -0.10) -> bool`
  - CLI `python -m bench.analyze` writes `bench/data/results/results.md`: primary test (A vs C, turn-5 duplicated chains), secondary (B vs C) with Holm, reuse means with CIs per setup and kind, per-turn tables of reuse and duplicated-chain rate, the non-inferiority verdict, and the mechanism summary (blocks by check, fix rate, justified share, missed duplications).

- [ ] **Step 1: Write the failing tests**: `test_mcnemar_known_values`: `mcnemar_exact(0, 6) ≈ 0.03125`, `mcnemar_exact(3, 3) == 1.0`, `mcnemar_exact(0, 0) == 1.0`. `test_bootstrap_constant`: all chains 0.5 → `(0.5, 0.5)`. `test_bootstrap_deterministic`: same seed, same interval. `test_holm`: `{"p": 0.01, "s": 0.04}` → `{"p": 0.02, "s": 0.04}`. `test_noninferior`: `-0.09` → True, `-0.11` → False.
- [ ] **Step 2: Run** — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "feat: benchmark analysis"`

### Task 12: Pilot and size check

**Files:**
- Create: `bench/README.md` (how to run each stage, the pilot checklist and its results)
- Modify: whatever the pilot shows is broken, each fix with a test in the owning task's test file

**Interfaces:**
- Consumes: everything.

- [ ] **Step 1: Build 2 pilot chains on seaborn:** `python -m bench.build --repo seaborn --chains 2 --seed 1 --pilot`. Record attempts, drops and their reasons, and the authoring sessions used.
- [ ] **Step 2: One setup C turn first**, inspect slopgate's output, finish the `slopgate.json` parser (Task 9 step 3) with a test on the recorded sample.
- [ ] **Step 3: Run the pilot:** `python -m bench.run --chains bench/data/pilot --setups A,B,C --pilot` (30 sessions).
- [ ] **Step 4: Check every item and record the answer in `bench/README.md`:**
  - the init event and system prompt show no user CLAUDE.md, plugins, memory or MCP servers;
  - setup C's Stop hook fired and a block continued the headless session (or it never needed to block — then plant a copy in a throwaway run to prove it);
  - which sandbox slopgate used (`bwrap` or unsandboxed);
  - every record file present for all 30 turns; score and analyze run end to end;
  - a write outside `/work` and `/out` did not reach the host;
  - seat usage: share of the limit used per session and per authoring call, and the projected time for 20 chains × 300 sessions.
- [ ] **Step 5: Size check (spec §10 step 5):** if 300 sessions plus building 18 more chains will not fit in about two weeks, record the decision to drop to 16 chains (4 per repo) in `bench/README.md` and the spec.
- [ ] **Step 6: Commit** `git add bench docs && git commit -m "docs: benchmark pilot results"`. Pilot chains and runs stay out of git except the chains themselves (`bench/data/pilot/<repo>/*/chain.json` and turn files), which are committed.
