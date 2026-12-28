# Reuse benchmark

Builds 5-turn task chains on public repos and runs a Claude Code agent through them under three setups:
A (plain), B (interface note of earlier turns), C (slopgate hooks). Then it scores and analyzes the runs.
The spec is `docs/superpowers/specs/2026-11-26-reuse-benchmark-design.md`; the plan is `docs/superpowers/plans/2026-11-30-reuse-benchmark.md`.

## Results

20 chains were built (5 each on seaborn, xarray, sympy and sphinx; seed 100; author Opus 5.5; $158.43
cost-equivalent). Sessions were run on the 10 seaborn and xarray chains under setups A and C only (agent
Sonnet 5.5; 100 sessions; $7.73 cost-equivalent). Setup B was not run, and sympy and sphinx were not run because
slopgate's index build for sympy (18,491 functions) ran out of memory in the 7.65 GiB Docker VM.

| | A (no slopgate) | C (slopgate) |
|---|---|---|
| Chains with a duplicated function by turn 5 | 1/10 | 2/10 |
| Turns resolved (all hidden tests pass) | 41/50 | 45/50 |
| Missing or timed-out turns | 0/50 | 0/50 |
| Mean wall time per turn | 26.7 s | 35.4 s |
| Mean tokens per turn | 97k | 98k |

- **Duplication:** the baseline agent duplicated logic in only 10% of chains, far below the 50.8% RepoReuse
  reports for earlier agents. With so little to remove, slopgate showed no reduction (exact McNemar p = 1.0;
  difference C - A +10 points, 95% CI [-20, +40]). 10 chains is underpowered for a real effect either way.
- **Correctness:** no cost. Resolve rate C - A +8 points, 95% CI [0, +18], above the -10 point
  non-inferiority margin.
- **Hook activity in C:** 7 blocks (1 copy, 6 judge questions); the agent fixed 5. 2 duplications were never
  flagged; they have not been hand-checked.
- **Cost:** C turns take about 33% longer (wall time; the cause was not broken down).

Full output: `bench/data/runs/results/results.md` (gitignored, regenerate with `bench.score` and `bench.analyze`).

## Credentials

- Claude: a long-lived token from `claude setup-token`. Export it only in the command that needs it:
  `export CLAUDE_CODE_OAUTH_TOKEN="$(cat ~/.slopgate-bench/claude-token)"`. It reaches the container by
  name only (`-e CLAUDE_CODE_OAUTH_TOKEN`), never on a command line, and only for model calls.
- agy (slopgate's judge, setup C only): `export BENCH_AGY_CONFIG=<login>/.gemini/antigravity-cli`. agy
  writes into this folder (project id, sqlite, logs), so each container gets a temporary copy, deleted
  after the run. The login itself is never mounted.

## Stages

```sh
python -m bench.env build                                   # image slopgate-bench:<slopgate sha>-<context hash>
python -c "from bench.env import warm_cache; warm_cache('seaborn')"   # slopgate install cache for setup C
python -m bench.build --repo seaborn --chains N --seed S [--pilot]    # bench/data/{chains,pilot}/<repo>/<chain_id>/
python -m bench.run --chains <dir> --setups A,B,C [--pilot]          # bench/data/runs[/pilot]/<setup>/<chain_id>/turn<k>/
python -m bench.score --chains <dir> --runs <runs root>              # <runs>/results/{scores,mechanism}.jsonl
python -m bench.analyze --runs <runs root>                           # <runs>/results/results.md
```

Every build stage except `env build` and `analyze` needs the Claude token; `run` with setup C also needs the agy
login. Chain RNG: each chain is seeded with its `chain_id` (`<repo>-<seed>-<n>`), not with `Chain.seed`.
`Chain.seed` records the CLI seed, which is part of the id. So one chain can be rebuilt alone from its id.

`build_log.jsonl` (next to the chains) logs one line per attempt event (`regenerate` with its reason, `drop`,
`pass`) and one `llm_call` per author-model call (`usage`, `total_cost_usd`, wall time). A usage-limit
reply waits 30 min and retries the same call (`usage_limit_pause`), in the build as in the harness.

## Pilot checklist

Phase 1 (smoke checks and one chain; image `slopgate-bench:b7f97cb-60a84e269a34`, Claude Code 2.1.325, agy 1.5.20).

- Isolation: the agent session's init event shows `mcp_servers: []`, `skills: []`, `slash_commands: []`, and only
  Claude Code's builtin plugins (`*@builtin`), with no user CLAUDE.md, user plugins or MCP. The auto-memory path is
  `/root/.claude/projects/-work/memory/`, inside the fresh container, so it is empty. `apiKeySource: none` (OAuth
  token).
- `claude -p` reads the prompt from stdin; `--json-schema` output is in `structured_output`.
- bypassPermissions as root works with `IS_SANDBOX=1`. The agent wrote `/work/x.py`, and run.py's stream-json
  helpers parse the records. Usage-limit and broken-session checks are false on a good session.
- Setup C: the Stop hook fires headless. A planted copy of `seaborn.utils.relative_luminance` was blocked
  ("Stop hook feedback: ... is a copy of ...") and the session continued and fixed it (round 2 found nothing).
  Hook time: 1.5 s, then 0.5-0.65 s. slopgate runs **unsandboxed** (no bwrap in the image) and says so.
  The real sample is `tests/fixtures/slopgate_block/`; `bench.run.parse_slopgate_blocks` reads it.
- agy needs a writable config dir (it writes `cache/default_project_id.txt`), hence the per-run copy. With the copy,
  slopgate's judge call returns `SUCCESS` with `structured_output` in about 2.5 s.
- Usage limits: Claude Code's texts (from its binary) include "You've hit your session limit", "You've hit your
  limit", "5-hour limit reached", "Usage limit reached". `bench.llm.is_limit` matches these and HTTP 429, never
  "Context limit reached". stream-json sessions also emit a `rate_limit_event` with `five_hour.utilization`.
- Chain build (seaborn, seed 1, 1 chain): 2 runs. Run 1 hit the session limit, and the old limit regex missed it,
  so 11 failed calls dropped 3 chains; that run is not representative. Run 2: chain `seaborn-1-1` passed on the 2nd
  attempt in 42 min (`seaborn-1-0` dropped at turn 4: `no_inject` ×3). 61 author calls, $7.41 cost-equivalent,
  167k output tokens. Both runs: 106 calls, $11.00, 250k output, 0.68M cache-write and 2.79M cache-read tokens.
- Container start overhead: about 1.5 s per author call (wall time minus API time).
- Open: every `no_repo_reuse` rejection in run 2 (5/5) had evidence made of methods, and a reference that built the
  class and called its methods on the instance. `bench.callgraph` drops calls on values, so only the class
  resolved. The passing chain's references call private methods unbound on a fake `self`
  (`_CategoricalPlotter._map_prop_with_hue(fake, ...)`). The `no_inject` drops likely share the cause (a reference
  module gets no edges into the repo). Seat share per call is not measured: the seat is shared with the operator's
  session.
