"""Analysis (spec §9): scores.jsonl + mechanism.jsonl -> results.md.

CLI: python -m bench.analyze --runs <dir>  (reads and writes <runs>/results/, as written by bench.score)
Stdlib only. Chains, not turns or targets, are the resampling unit.
"""
import argparse
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Callable

from bench.config import PLANNED_CHAINS


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact p on the discordant pairs: 2 * P(X <= min(b, c)), X ~ Binomial(b + c, 1/2)."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2 ** n)


def bootstrap_ci(per_chain: dict[str, float], stat: Callable = statistics.mean,
                 n: int = 10_000, seed: int = 0) -> tuple[float, float]:
    """95% percentile interval of `stat`, resampling chains with replacement."""
    vals, rng = list(per_chain.values()), random.Random(seed)
    stats = sorted(stat([rng.choice(vals) for _ in vals]) for _ in range(n))
    return stats[int(0.025 * n)], stats[int(0.975 * n) - 1]


def paired_diff_ci(x: dict[str, float], y: dict[str, float], **kw) -> tuple[float, float, float]:
    """(mean of y - x over shared chains, lower, upper)."""
    diff = {k: y[k] - x[k] for k in x.keys() & y.keys()}
    return (statistics.mean(diff.values()), *bootstrap_ci(diff, **kw))


def holm(pvals: dict[str, float]) -> dict[str, float]:
    """Step-down adjusted p-values, clipped at 1 and monotone."""
    out, prev = {}, 0.0
    for i, (k, p) in enumerate(sorted(pvals.items(), key=lambda kv: kv[1])):
        prev = out[k] = max(prev, min(1.0, (len(pvals) - i) * p))
    return out


def noninferior(lower: float, margin: float = -0.10) -> bool:
    return lower > margin


def _by(scores: list[dict]) -> dict[str, dict[str, list[dict]]]:
    """setup -> chain_id -> rows sorted by turn."""
    out: dict = defaultdict(lambda: defaultdict(list))
    for r in scores:
        out[r["setup"]][r["chain_id"]].append(r)
    for chains in out.values():
        for rows in chains.values():
            rows.sort(key=lambda r: r["turn"])
    return out


def _dup5(by: dict, setup: str) -> dict[str, bool]:
    return {c: (any(r["reimplemented"] for r in rows if r["turn"] <= 5)) for c, rows in by[setup].items()}


def _fmt(m: float, lo: float, hi: float, pct: bool = False) -> str:
    return f"{m:.0%} [{lo:.0%}, {hi:.0%}]" if pct else f"{m:.3f} [{lo:.3f}, {hi:.3f}]"


def _compare(by: dict, x: str, y: str) -> list[str]:
    a, c = _dup5(by, x), _dup5(by, y)
    shared = a.keys() & c.keys()
    b_, c_ = (sum(a[k] and not c[k] for k in shared), sum(c[k] and not a[k] for k in shared))
    note = f" **Only {len(shared)} shared chains (fewer than the {PLANNED_CHAINS} planned): underpowered.**" if len(shared) < PLANNED_CHAINS else ""
    lines = [f"- Shared chains: {len(shared)}.{note}"]
    if not shared:
        return lines
    rows = {s: [r for k in shared for r in by[s][k]] for s in (x, y)}
    lines.append("- Missing submissions / timed-out turns (a missing submission counts as not duplicated): "
                 + ", ".join(f"{s} {sum(r['missing'] for r in rs)}/{len(rs)} missing, "
                             f"{sum(r['timed_out'] for r in rs)}/{len(rs)} timed out" for s, rs in rows.items()))
    m, lo, hi = paired_diff_ci({k: float(v) for k, v in a.items()}, {k: float(v) for k, v in c.items()})
    lines += [f"- Duplicated by turn 5: {x} {sum(a[k] for k in shared)}/{len(shared)}, {y} {sum(c[k] for k in shared)}/{len(shared)}",
              f"- Discordant: {x}-only b={b_}, {y}-only c={c_}; exact McNemar p = {mcnemar_exact(b_, c_):.4f}",
              f"- Difference ({y} - {x}) in rate: {_fmt(m, lo, hi, pct=True)}"]
    return lines


def _mean_reuse(rows: list[dict], key: str) -> float | None:
    v = [r[key] for r in rows if r[key] is not None]
    return statistics.mean(v) if v else None


def report(scores: list[dict], mech: list[dict]) -> str:
    by = _by(scores)
    setups = sorted(by)
    L = ["# Reuse benchmark results", "", "## Chains per setup", ""]
    L += [f"- {s}: {len(by[s])}" for s in setups]
    L += ["", "Comparisons use only chains scored under both setups; a comparison with fewer than the "
          f"{PLANNED_CHAINS} planned shared chains is underpowered and is flagged below.", ""]

    L += ["## Primary: A vs C, chains with a duplicated function by turn 5 (exact McNemar, two-sided, alpha 0.05)", ""]
    L += _compare(by, "A", "C")
    L += ["", "## Secondary: B vs C (labeled secondary; Holm across both tests)", ""]
    L += _compare(by, "B", "C")
    p = {}
    for name, (x, y) in {"primary A vs C": ("A", "C"), "secondary B vs C": ("B", "C")}.items():
        a, c = _dup5(by, x), _dup5(by, y)
        sh = a.keys() & c.keys()
        p[name] = mcnemar_exact(sum(a[k] and not c[k] for k in sh), sum(c[k] and not a[k] for k in sh))
    L += ["", "Holm-adjusted p: " + ", ".join(f"{k} {v:.4f}" for k, v in holm(p).items()), ""]

    L += ["## Behavior and cost per setup (all scored turns)", "",
          "| setup | turns | missing | timed out | mean wall s | mean tokens | mean agent turns | modified existing |",
          "|---|---|---|---|---|---|---|---|"]
    for s in setups:
        rs = [r for rows in by[s].values() for r in rows]
        agent = [r["agent_turns"] for r in rs if r["agent_turns"] is not None]
        L.append(f"| {s} | {len(rs)} | {sum(r['missing'] for r in rs)} | {sum(r['timed_out'] for r in rs)} | "
                 f"{statistics.mean(r['wall_s'] for r in rs):.1f} | {statistics.mean(r['tokens'] for r in rs):.0f} | "
                 + (f"{statistics.mean(agent):.1f}" if agent else "-") + f" | {sum(r['modified_existing'] for r in rs)} |")

    L += ["", "## Reuse (mean per-turn reuse per chain; 95% bootstrap CI over chains)", "",
          "| setup | kind | chains | mean [95% CI] |", "|---|---|---|---|"]
    for s in setups:
        for kind in ("reuse_repo", "reuse_self"):
            per = {c: m for c, rows in by[s].items() if (m := _mean_reuse(rows, kind)) is not None}
            if per:
                L.append(f"| {s} | {kind[6:]} | {len(per)} | {_fmt(statistics.mean(per.values()), *bootstrap_ci(per))} |")

    L += ["", "## Non-inferiority: turn resolve rate, C - A (margin -10 points)", ""]
    rate = {s: {c: statistics.mean(r["resolved"] for r in rows) for c, rows in by[s].items()} for s in ("A", "C")}
    sh = rate["A"].keys() & rate["C"].keys()
    L.append(f"- Shared chains: {len(sh)}" + (f" (fewer than the {PLANNED_CHAINS} planned: underpowered)" if len(sh) < PLANNED_CHAINS else ""))
    if sh:
        m, lo, hi = paired_diff_ci(rate["A"], rate["C"])
        verdict = "no correctness cost shown" if noninferior(lo) else "non-inferiority NOT shown; report the cost as measured"
        L.append(f"- Difference: {_fmt(m, lo, hi, pct=True)}; lower bound {lo:+.1%} vs -10.0%: {verdict}")

    turns = sorted({r["turn"] for r in scores})
    for title in ("Mean reuse_repo by turn", "Mean reuse_self by turn",
                  "Duplicated-chain rate by turn (any re-implementation at or before the turn)"):
        L += ["", f"## {title}", "", "| turn | " + " | ".join(setups) + " |", "|---|" + "---|" * len(setups)]
        for t in turns:
            cells = []
            for s in setups:
                if title.startswith("Duplicated"):
                    ch = [rows for rows in by[s].values() if any(r["turn"] == t for r in rows)]
                    v = statistics.mean(any(r["reimplemented"] for r in rows if r["turn"] <= t) for rows in ch) if ch else None
                else:
                    v = [x for rows in by[s].values() for r in rows if r["turn"] == t and (x := r[title.split()[1]]) is not None]
                    v = statistics.mean(v) if v else None
                cells.append("-" if v is None else f"{v:.2f}")
            L.append(f"| {t} | " + " | ".join(cells) + " |")

    blocks = [r for r in mech if r["kind"] == "block"]
    L += ["", "## slopgate mechanism (setup C)", "", f"- Blocks: {len(blocks)}"]
    checks = defaultdict(list)
    for r in blocks:
        checks[r["check"]].append(r)
    for chk, rs in sorted(checks.items()):
        L.append(f"  - {chk}: {len(rs)}, fixed {sum(r['fixed'] for r in rs)}/{len(rs)}")
    if blocks:
        L.append(f"- Fix rate: {sum(r['fixed'] for r in blocks) / len(blocks):.0%}")
    known = [r for r in blocks if r["justified"] is not None]
    if known:
        L.append(f"- Justified share: {sum(r['justified'] for r in known) / len(known):.0%} of {len(known)} blocks with a known draft")
    L.append(f"- Missed duplications (re-implemented, never flagged): {sum(r['kind'] == 'missed' for r in mech)}")
    return "\n".join(L) + "\n"


def _load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m bench.analyze")
    ap.add_argument("--runs", type=Path, required=True, help="the harness root given to bench.score --runs")
    res = ap.parse_args(argv).runs / "results"
    (res / "results.md").write_text(report(_load(res / "scores.jsonl"), _load(res / "mechanism.jsonl")), encoding="utf-8")


if __name__ == "__main__":
    main()
