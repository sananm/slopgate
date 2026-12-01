# Reuse benchmark: design

Status: draft for review, 2026-11-26.

## 1. Intent

slopgate's results so far are in-sample: the structural rules were checked on three repos I already knew, and the semantic check was tuned and labeled on those same repos. A paper needs a number that slopgate's author did not shape: **does installing slopgate lower how often a coding agent rewrites logic that already exists, on tasks and repos slopgate has never seen, and at what cost to correctness and time?**

The RepoReuse paper (Ma, Wang et al., arXiv:2609.35357, CC BY 4.0) measured exactly this problem (duplicated logic in 50.8% of task chains by turn 5) but its tasks and code are not public. We rebuild a small version with its published method (Section 3, Appendices A–B) and score with its published metrics. We also ask the authors for their data; if it arrives, it replaces or extends ours (§12).

Audience: the paper's evaluation section, and a reviewer who suspects the result was tuned.

## 2. Goals, non-goals, anti-goals

**Goals**
- G1. 20 five-turn task chains on public Python libraries slopgate was never tuned on, built by an automated pipeline following RepoReuse, each turn verified by execution.
- G2. Run every chain under 3 setups (§6) with the same agent, and score reuse, duplication, correctness and cost with RepoReuse's definitions.
- G3. Headline: duplicated-chain rate by turn 5, per setup, with a paired comparison and an honest confidence interval.
- G4. Mechanism evidence: for every slopgate block, did the agent then call the existing function?
- G5. Everything reproducible from one command per stage, with tasks published (they are built from permissively licensed code).

**Non-goals**
- Numbers directly comparable to the paper's. Different tasks, different agents (they used mini-SWE-agent and OpenCode; slopgate only runs as Claude Code hooks).
- Other harnesses, other languages, a leaderboard.
- Evaluating slopgate's execution prover on its own. It runs as part of slopgate, and its share of blocks is reported, nothing more.
- Mining real commit history (approach 2 below). A possible later add-on.

**Anti-goals** (would make the result worthless even if everything runs)
- Tuning slopgate on this benchmark. slopgate is frozen (§6.1) before the first scored run. Any change afterwards means rerunning every slopgate run and saying so.
- Hand-writing or hand-editing tasks. Tasks come only from the pipeline; a bad task is dropped by rule and the drop is logged, never fixed by hand.
- Leaking targets: a requirement must never name the functions it expects reused.
- The same model family writing the tasks and judging reuse in slopgate (§5.1).
- Grading slopgate with its own method. The outcome metrics (§8) are RepoReuse's call-graph rules, which share no code or idea with slopgate's checks.

## 3. Approaches considered

1. **Rebuild RepoReuse's pipeline (chosen).** Call-graph scan, model-guided evidence walk, model-written turn, execution verification, agent's own output carried into the next turn. Automatic, scales, same method and metrics as the published baseline, measures both repo reuse and self reuse. Cost: tasks are synthetic.
2. **Mine real history.** Revert commits where a developer added a function reusing internals, ask the agent to re-add it. Real tasks and human ground truth, but mostly single-turn (no self reuse), training-data contamination, and few suitable commits.
3. **Hand-write ~15 chains.** Highest quality per task, but small and written by the tool's author, which is the in-sample problem we are escaping.

Chosen: 1, at the small size: **20 chains × 5 turns × 3 setups = 300 agent sessions** (Sanan's choice).

## 4. Repositories

Four libraries, 5 chains each. Each must satisfy RepoReuse's conditions: multi-file, mostly pure Python, a rich internal layer under the public API, and a release that installs cleanly on Python 3.12 (§7.2).

| Repo | Why | License |
|---|---|---|
| seaborn | used in the paper's examples; deep `_core` internals | BSD-3 |
| xarray | large internal layer (`core/`), pure Python | Apache-2.0 |
| sympy | very large, many internal helpers | BSD-3 |
| sphinx | different domain (docs tooling), internal utils | BSD-2 |

Pinned commit per repo: a recent release tag that supports Python 3.12 (§7.2 explains why not SWE-bench's recipes). Builder records the four SHAs in `bench/repos.toml`. None of these were used to tune slopgate; the only repos slopgate saw were `predictive-scaling` and two private ones.

If a repo fails setup or yields too few valid chains (§5.5), replace it with another mature pure-Python library (pylint, then requests) and log the swap.

## 5. Building the chains

All construction code lives in `bench/` in the slopgate repo (a separate package; it imports nothing from `slopgate`). Outputs go to `bench/data/chains/<repo>/<chain_id>/`.

### 5.1 Models

- **Author model:** Claude Opus 5.5 through `claude -p --model claude-opus-5-5 --output-format json --json-schema <schema> --setting-sources project --strict-mcp-config --disable-slash-commands`, run from an empty temporary directory with no tools needed (all inputs are in the prompt). Structured output is required; a reply that fails the schema counts as a failed attempt.
- **Agent under test:** Claude Sonnet 5.5 (§7.1).
- **slopgate's semantic judge:** Gemini 4 Hydrogen via `agy`, unchanged. So the task author (Claude) and slopgate's judge (Gemini) are different families. The author and the agent share a family, as in RepoReuse (GPT authored, GPT among the tested). This is stated as a limitation.

Prompts: RepoReuse's Appendix B.1 prompts, used verbatim except for placeholders, with a credit line. They are saved in `bench/prompts/` with `PROMPTS.md` noting source and license.

### 5.2 Stage 1: call graph

For each repo at its pinned commit, an AST scan (stdlib `ast`, no imports executed) produces `graph.json`:
- **Nodes:** every module-level function and method: qualname, file, line range, signature text, docstring (first 300 chars), number of statements.
- **Edges:** caller → callee, resolved best-effort by name: same-module names, `from x import y` / `import x as z` aliases within the repo, `self.m` / `cls.m` to the method of the enclosing class (and its first-party bases), `super().m`. Unresolved calls are dropped. Precision over recall: a wrong edge is worse than a missing one.
- **Candidate start symbols:** not in a test directory, not a dunder, ≥ 5 statements, and *internal*: any path segment or the name starts with `_`, or the module is not re-exported in the package's top-level `__init__`/`__all__`. This matches RepoReuse's "undocumented internal subpackages".

Edge resolution is reused later by the scorer (§8), so it lives in one module, `bench/callgraph.py`, with tests on small fixtures.

### 5.3 Stage 2: evidence walk (turn by turn)

The walk follows the B.1 evidence prompt: the model sees the symbols collected so far, the current symbol's source, and a menu of up to 12 neighbors (callers and callees from the graph, plus same-module siblings), and either expands one or stops.
- Collect **3–5 symbols** (`{lo}=3`, `{hi}=5`; the paper does not give its values, so these are our call).
- At most 10 hops. Fewer than 3 symbols when it stops, or a hop limit hit below 3, means the walk is redone from a new start (up to 3 tries per turn).
- **Turn 1** starts from a random candidate symbol (seeded, §11).
- **Turns 2–5** start from the previous turn's *reference* module, so earlier-turn functions are natural reuse targets. As in the paper, one repo symbol that is near the walk (a graph neighbor of a collected symbol) and not used by any earlier turn of this chain is **injected** into the pack, so later turns keep needing repo code rather than only wrapping their own.
- Chains in the same repo must not share a turn-1 start symbol, and a symbol may be a reuse target in at most 2 chains of a repo, to spread coverage.

### 5.4 Stage 3: writing the turn

The B.1 authoring prompt gets the evidence pack (with full source), the walk's one-line task sketch, the package layout (directory tree of the package, depth 3), and the previous turns' requirements and reference modules. It returns six blocks: `module_name`, `goal`, `functions` (3 functions: name, signature, returns, behavior), `solution`, `calls` (8–14 single-line calls with predicted reprs), `read_targets`.

From these the pipeline writes the turn's **requirement** in RepoReuse's format (A.3): behavior description, exact file path and import name of the module to create, then for each function its signature, behavior and a precise return contract. The module goes inside the package at a path the author chose (for example `seaborn/_core/color_mapping.py`), so it sits beside real code.

### 5.5 Stage 4: verification (every turn must pass all of these)

Run in the repo's environment (§7.2) with a 60 s timeout per call and per check.
1. **Ground-truth outputs:** run each call against the reference module twice in fresh processes. Keep a call only if it returns without error and both runs give the same `repr`. The expected value is the real `repr`, never the model's prediction.
2. **Coverage:** ≥ 8 kept calls, and every one of the 3 functions has ≥ 2 kept calls. Otherwise regenerate the turn (up to 3 attempts, then regenerate the walk, then drop the chain).
3. **Reference passes** all kept calls (by construction, but rechecked after writing the test file).
4. **Empty implementation fails:** a module whose functions all `raise NotImplementedError` must fail every call, and one whose functions all `return None` must fail at least 75% of calls. Otherwise the tests are too weak; regenerate.
5. **Real reuse:** the reference module, scanned with `bench/callgraph.py`, calls at least one evidence-pack repo symbol and, for turns 2–5, at least one function from an earlier turn. Otherwise regenerate.
6. **No leak:** the requirement text contains no qualname or bare name of any reuse target (word-boundary match), and no file path of one. Otherwise regenerate.
7. **No overwrite:** the module path does not already exist in the repo.

A turn that passes is written into the chain's construction copy of the repo, so the next turn can depend on it.

**Reuse targets** for scoring are taken from the reference module's actual calls (check 5's scan), split into **repo targets** (functions in the pinned repo) and **self targets** (functions from earlier turns of this chain). These, not the evidence pack, are the ground truth, as in the paper.

**Independent audit:** after a chain's 5 turns pass, a fresh checkout of the pinned commit gets all 5 reference modules installed and reruns all 5 turns' tests. Any failure drops the chain.

**Yield:** build until 20 chains pass (5 per repo). The pipeline logs every regeneration and drop with its reason; the paper reports totals ("N attempts for 20 chains").

**Sanity read (not a filter):** Sanan reads one full chain per repo before the scored runs and may stop the build if tasks are nonsense, but does not edit or select tasks. If the read leads to a pipeline change, all chains are rebuilt.

### 5.6 Chain files

`bench/data/chains/<repo>/<chain_id>/`:
- `chain.json`: repo, pinned SHA, seed, author model, prompt version, and per turn: requirement text, module path, function specs, reuse targets (repo/self), read targets, test calls with expected reprs, evidence pack.
- `turn<k>_reference.py`: reference solutions (never shown to the agent).
- `turn<k>_test.py`: generated pytest file that imports the module by name and asserts each call's `repr`.

## 6. Setups

All three get the same requirement and the same delivery wording (B.2: work in the checkout, deliver exactly this module, the repo may contain modules to reuse, do not modify existing files, check your work). So a generic nudge to reuse is present everywhere, as in the paper.

| Setup | Historical note (turns 2–5) | slopgate hooks |
|---|---|---|
| **A. Baseline** | none | none |
| **B. Interface note** | B.2 interface note: for each earlier turn, its module and each function's signature, return contract and behavior, plus the sentence encouraging reuse | none |
| **C. slopgate** | none | installed |

A is the floor, B is RepoReuse's best published fix (30.0% → 67.8% self reuse on their setup), C is the tool. C deliberately gets no note, so A vs C isolates slopgate and B vs C compares it against the published fix.

Stretch (only if the pilot shows usage limits allow): **D. slopgate + note**, the setup a real user would run. Not part of the 300.

### 6.1 Freezing slopgate

Setup C uses slopgate at a recorded commit (currently `main` at `b7f97cb`), installed in its own venv, with all constants as shipped (`SEMANTIC_CUTOFF = 0.80`, judge settings, `MAX_BLOCKING_ROUNDS = 2`). The commit SHA and `agy` version are written into every run record. Bugs found during the runs are logged, not fixed, unless they crash slopgate; a crash fix means rerunning all of setup C.

## 7. Running the agent

Harness: `bench/run.py` on the host, starting one container per turn and running sessions sequentially (parallel runs would compete for the same usage limits and make timing noisy).

### 7.1 Agent and isolation

Each turn is one fresh headless session:

```
claude -p <prompt> --model claude-sonnet-5-5 --output-format stream-json --verbose
       --setting-sources project --strict-mcp-config --disable-slash-commands
       --permission-mode bypassPermissions --no-session-persistence
```

- Sonnet 5.5 is our call: it is the common choice for agentic coding and uses less of the seat's limits than Opus. One model only at this size.
- **Isolation is a hard requirement:** no user CLAUDE.md, no user plugins or hooks (Sanan's setup has several that inject context), no memory, no MCP servers. `--setting-sources project` limits settings to the workdir's `.claude/settings.json`, which holds only slopgate's hooks in setup C and nothing in A and B. `--bare` cannot be used because it skips hooks. The pilot must confirm from a session's init event and system prompt that nothing from `~/.claude` loaded; if user memory files still load, run with a dedicated `CLAUDE_CONFIG_DIR` that holds only the login.
- **Containment: a Docker container per run (Sanan's choice).** The agent runs with all permissions, so every session runs inside a throwaway Linux container built from one image (`bench/docker/`): Python 3.12, the four repos' prepared trees and venvs, Claude Code at a pinned version, `agy`, and slopgate at its frozen commit. Claude Code's own sandbox is off; the container is the boundary. The container mounts only that run's workdir and an output directory, never the host home directory. Network is allowed (the agent and the judge need their APIs).
  - **slopgate's own sandbox inside the container:** it uses `bwrap` if that works in the container, otherwise it runs its execution check unsandboxed and its summary line says "running unsandboxed". Both are acceptable inside a disposable container; which one happened is recorded per run. This is the same for every setup C run.
  - **Auth:** Claude Code logs in with a long-lived token (`claude setup-token`) passed as an environment variable; `agy` with its own login copied into the image's config at run time, never baked into the image. The pilot confirms both work with the university seat.
  - The pilot verifies a write outside the mounted workdir does not reach the host.
- **Limits per turn:** 20 minutes wall clock, then the session is killed. As in the paper, errors, timeouts and limits are not retried: the turn is scored on whatever file exists at the required path. Exception: a session that fails because the subscription usage limit was hit is not a result; the harness pauses until the limit resets and reruns that turn from the same starting workspace.

### 7.2 Workspaces and environment

- **Python version (our call):** slopgate needs Python 3.11+ and runs candidate functions on the workdir's `.venv` interpreter, while several SWE-bench recipes pin 3.9. So we do not use SWE-bench's recipes: each repo is pinned to a recent release commit that supports Python 3.12, installed with the repo's own dev requirements under Python 3.12, and the full `pip freeze` is recorded. §4's "SWE-bench install table" condition is replaced by this.
- One venv per repo with those dependencies, built once. The repo itself is installed in editable mode *in the workdir*, not the venv's original copy: each run gets its own copy of the pinned checkout, and the harness runs `pip install -e . --no-deps` into a per-run venv cloned from the repo's base venv (or, if cloning is too slow, sets `PYTHONPATH` to the workdir; the pilot picks one and checks that `import <pkg>` resolves to the workdir).
- **Workspace preparation (as RepoReuse A.1):** before turn 1, every test file is deleted (`test_*.py`, `*_test.py`, `conftest.py`, test directories, cached test listings), keeping test helpers the package imports at runtime, and the package must still import. Git history is removed: the stripped tree becomes a fresh repo with one commit (slopgate's snapshot needs a git repo; `git log` must not expose later changes). The harness commits after each turn, so every turn's diff is recoverable. The hidden tests for a turn are copied in only after the agent stops, run from a temporary directory with a 600 s timeout, and removed. Same prepared tree for all three setups.
- **Setup C warm cache:** slopgate's embedding cache lives in `<workdir>/.git/slopgate/`. Embedding a whole repo is slow (about 280 s per 1,500 functions; sympy is far larger), so it is built once per repo with `slopgate install` on the *prepared* tree (tests already deleted, so slopgate can never name a test helper) and copied into each run's `.git/slopgate/`. The cache is keyed by source hash, so copying is safe.
- **Carry forward:** the agent's own submission for turn t stays in the workspace for turn t+1, as in the paper. Turn t+1's tests exercise only turn t+1's functions, so they are fair even if turn t was wrong, except through reuse.
- **Changes to existing files** are allowed to remain (the agent was told not to) but are counted per turn as a violation.

### 7.3 Per-turn records

`bench/data/runs/<setup>/<chain_id>/turn<k>/`:
- `transcript.jsonl` (stream-json), `result.json` (exit, wall time, turns, token counts from the result event),
- `submission.py` (the file at the required path, if any), `diff.patch` (whole workspace),
- `tests.json` (per call: pass/fail/error),
- setup C only: `slopgate.json`, parsed from slopgate's `rounds.json` and hook output in the transcript: each block's round, check (copy, near-copy, reimplementation, semantic question), new function, existing function named, and the hook's run time.

## 8. Metrics

All computed by `bench/score.py` from the records above and `chain.json`; none read slopgate's own verdicts except the mechanism metrics in §8.3.

### 8.1 Outcome (RepoReuse definitions, Section 3.3)

- **Reuse rate** per turn, separately for repo and self targets: share of targets the submission calls, by a real call edge found with `bench/callgraph.py` on the submission (name matching through imports and attribute access, the paper's "value-reference name matching"). Each target scores 0/1. Self targets exist from turn 2.
- **Re-implementation** (verified against the paper's Section 3.3 text): a target f is re-implemented at turn t if the submission does not call f but calls at least 80% of the non-builtin functions f itself calls. Only targets that call at least 3 such functions are eligible.
  - **f's callee set is always taken from the reference version of f** (repo code for repo targets, the reference solution for self targets), fixed when the chain is built. Our call: it is the same for every setup and cannot depend on what the agent wrote earlier.
  - If the agent's earlier submission is missing or does not define f, a self target f still counts and is "not called" unless the submission calls a function of that name from that module. Our call, fixed before scoring.
- **Duplicated chain:** a chain with any re-implementation at or before turn t. **Duplicated-chain rate by turn 5 is the headline.**
- **Pass rate** (share of a turn's test calls passed) and **resolve rate** (share of turns with all calls passed).

### 8.2 Behavior and cost

- **Exploration recall:** share of read targets whose file and line range the agent opened, from Read tool calls and grep/cat commands in the transcript. Secondary; it explains reuse.
- Wall time per turn, agent turns, tokens, and in setup C the time spent in slopgate hooks.
- Existing-file modifications per turn.
- Missing submissions.

### 8.3 slopgate mechanism (setup C only)

- Blocks and semantic questions per turn, by check.
- **Fix rate:** for each block, did the final submission call the existing function slopgate named (or move the logic into a shared place it now calls)?
- **Justified blocks:** a block is justified if the external metric agrees (the named existing function is a reuse target the submission's earlier draft re-implemented, or the drafts' code equals it structurally). The rest are listed in full in the paper with the agent's reply, as the false-positive evidence. Not hand-labeled by Sanan or me, to keep it independent.
- **Missed duplications:** re-implementations in setup C that slopgate never flagged, grouped by why (below the semantic cutoff, judge said distinct, filtered out, round limit reached).

## 9. Analysis

- **Pairing:** every chain runs under every setup, so comparisons are paired by chain.
- **Primary test (fixed in advance):** duplicated-chain rate by turn 5, **A vs C**, exact McNemar test on the 20 paired chain outcomes, two-sided, α = 0.05, with a 95% confidence interval for the difference.
- **Secondary:** B vs C on the same outcome, reported with its interval and labeled secondary; Holm correction across the two if both are presented as tests. A result where only the secondary is significant is reported as such, not promoted.
- **Reuse rates:** mean per-target reuse per setup with 95% CIs from a bootstrap over chains (10,000 resamples; chains, not targets, are the unit, because targets in a chain are correlated).
- **Per-turn curves:** reuse and duplicated-chain rate by turn for each setup, the paper's main figure shape.
- **Correctness guard (non-inferiority, fixed in advance):** paired difference in turn resolve rate, C − A, bootstrap over chains. The paper claims "no correctness cost" only if the lower bound of the 95% interval is above **−10 percentage points**. Otherwise it reports the cost as measured.
- **Power, stated up front:** 20 paired chains can show a large effect (for example 50% → 15% duplicated chains) and cannot reliably show a small one (50% → 40%). If the result is not significant, the paper says the benchmark was too small to tell, not that slopgate has no effect.
- **One run per chain and setup.** Agent randomness is not averaged out at this size; this is a stated limitation. If limits allow after the 300, the first repeat target is a second run of setups A and C.

## 10. Order of work

1. **Environments:** the Docker image with four repos pinned, prepared and installed; `import` checks pass inside the container.
2. **Call graph and scorer core** (`bench/callgraph.py`) with fixture tests, since both construction and scoring depend on it.
3. **Pipeline** (walk, author, verify, audit) and build **2 pilot chains** on one repo.
4. **Pilot runs:** the 2 chains × 3 setups (30 sessions), in the container. Verify isolation, auth, containment, which sandbox slopgate used, slopgate hooks firing headless (`Stop` blocks continue the session), records, scoring end to end. Measure seat usage per session.
5. **Size check:** if the pilot shows 300 sessions will not fit the seat's limits in about two weeks, drop to 16 chains (4 per repo) before building more, and record that.
6. **Build all 20 chains**, then the sanity read (§5.5).
7. **Scored runs:** 300 sessions, in an order that interleaves setups per chain (A, B, C for chain 1, then chain 2, …) so a mid-way limit or model change hits all setups equally.
8. **Scoring, analysis, write-up.**

The pilot chains are not part of the 20.

## 11. Reproducibility and publication

- Seeds: one seed per chain for start-symbol choice and injection; recorded in `chain.json`. Model outputs are not deterministic, so the published chains are the artifact, not the seed.
- Every record carries: slopgate SHA, `agy` version, Claude Code version, model IDs, repo SHA, prompt version.
- **Published in the repo:** `bench/` code, prompts (with RepoReuse credit), the 20 chains with tests and references, aggregate results and per-turn score tables.
- **Not committed:** transcripts and workspaces (large); kept locally and archived. They contain only public library code and model output, so they could be shared on request.
- All code involved is public, so sending it to Google through `agy` raises no privacy issue (unlike the private repos used earlier).

## 12. If the authors send their data

Their 75 chains run through the same harness and scorer (the formats map: requirement, module path, targets, tests), under the same 3 setups. That gives a result on tasks we did not generate at all, and comparability with their baselines on the reuse metric (still not on harness). Our 20 chains stay in the paper as the replication of the method.

## 13. Left to the builder

- Exact neighbor-menu construction and ordering in the walk (§5.3), within the 12-item limit.
- The JSON schemas for the two author prompts' outputs.
- How `bench/callgraph.py` handles star imports, decorators and nested functions (document each choice and test it).
- Venv cloning vs `PYTHONPATH` (§7.2), decided in the pilot.
- How exploration recall maps grep/cat commands to line ranges (§8.2); a file-level fallback is acceptable if documented.

## 14. Limitations to state in the paper

- Synthetic tasks; the author and the agent are both Claude.
- One agent, one model, one run per cell, 20 chains.
- Libraries are likely in the agent's training data; the tasks themselves are new.
- Our harness is Claude Code, so numbers are not directly comparable to RepoReuse's.
- Walk parameters the paper does not publish were chosen by us.
