import pytest

import json

from bench import analyze
from bench.analyze import bootstrap_ci, holm, mcnemar_exact, noninferior, paired_diff_ci, report


def test_mcnemar_known_values():
    assert mcnemar_exact(0, 6) == pytest.approx(0.03125)
    assert mcnemar_exact(3, 3) == 1.0
    assert mcnemar_exact(0, 0) == 1.0


def test_bootstrap_constant():
    assert bootstrap_ci({"a": 0.5, "b": 0.5, "c": 0.5}) == (0.5, 0.5)


def test_bootstrap_deterministic():
    d = {str(i): i / 7 for i in range(7)}
    assert bootstrap_ci(d, seed=3) == bootstrap_ci(d, seed=3)


def test_paired_diff_uses_shared_chains():
    mean, lo, hi = paired_diff_ci({"a": 0, "b": 1, "x": 1}, {"a": 1, "b": 1, "y": 0})
    assert mean == 0.5 and lo <= mean <= hi


def test_holm():
    assert holm({"p": 0.01, "s": 0.04}) == pytest.approx({"p": 0.02, "s": 0.04})


def test_noninferior():
    assert noninferior(-0.09) and not noninferior(-0.11)


def _row(chain, setup, turn, dup=(), resolved=True, repo=1.0, missing=False, timed_out=False):
    return {"chain_id": chain, "setup": setup, "turn": turn, "reuse_repo": repo, "reuse_self": None,
            "reimplemented": list(dup), "resolved": resolved, "missing": missing, "timed_out": timed_out,
            "wall_s": 10.0, "tokens": 100, "agent_turns": None if missing else 4, "modified_existing": 1}


def test_report_runs_and_flags_small_n():
    scores = [_row(c, s, t, dup=["f"] if (s == "A" and t == 2) else ())
              for c in "xyz" for s in "ABC" for t in range(1, 6)]
    mech = [{"chain_id": "x", "turn": 1, "kind": "block", "check": "clone", "fixed": True, "justified": None},
            {"chain_id": "x", "turn": 2, "kind": "missed", "target": "f"}]
    md = report(scores, mech)
    assert "fewer than the 20 planned" in md and "A vs C" in md and "Holm" in md and "clone" in md


def test_report_counts_missing_and_timeouts():
    scores = [_row(c, s, t, missing=(s == "C" and t == 5), timed_out=(s == "C" and t == 5))
              for c in "xy" for s in "AC" for t in range(1, 6)]
    md = report(scores, [])
    primary = md.split("## Secondary")[0]
    assert "A 0/10 missing, 0/10 timed out, C 2/10 missing, 2/10 timed out" in primary
    assert "| C | 10 | 2 | 2 | 10.0 | 100 | 4.0 | 10 |" in md


def test_planned_chains_from_config_and_cli_uses_runs_dir(tmp_path, monkeypatch):
    scores = [_row(c, s, t) for c in "xyz" for s in "AC" for t in range(1, 6)]
    monkeypatch.setattr(analyze, "PLANNED_CHAINS", 3)
    md = report(scores, [])
    primary = md.split("## Secondary")[0]
    assert "fewer than the 3 planned shared chains" in md and "underpowered" not in primary.split("## Primary")[1]
    assert "planned: underpowered" not in md  # non-inferiority: 3 shared chains
    res = tmp_path / "runs" / "results"
    res.mkdir(parents=True)
    (res / "scores.jsonl").write_text("".join(json.dumps(r) + "\n" for r in scores))
    (res / "mechanism.jsonl").write_text("")
    analyze.main(["--runs", str(tmp_path / "runs")])
    assert "A vs C" in (res / "results.md").read_text()
