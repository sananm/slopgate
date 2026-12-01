import json
from dataclasses import asdict
from pathlib import Path

from bench import score
from bench.callgraph import Graph, build_graph
from bench.chain import Chain, FunctionSpec, ReadTarget, Target, TestCall, Turn

COLOR = "seaborn._core.color_mapping.color_lookup"


def _turn(k: int, targets: list[Target], read_targets: list[ReadTarget] | None = None) -> Turn:
    return Turn(k, f"pkg.m{k}", f"pkg/m{k}.py", "goal", [FunctionSpec(f"f{k}", f"def f{k}(x)", "x", "x")], "req",
                targets, read_targets or [], [TestCall("f(1)", "1"), TestCall("f(2)", "2")], [], "")


def _chain(turns: list[Turn]) -> Chain:
    return Chain("c1", "seaborn", "abc", 1, "m", 1, turns)


def _rec(rec: Path, submission: str | None, statuses=("pass", "pass"), transcript: list[dict] = (),
         slopgate: dict | None = None) -> Path:
    rec.mkdir(parents=True)
    if submission is not None:
        (rec / "submission.py").write_text(submission)
    (rec / "transcript.jsonl").write_text("".join(json.dumps(e) + "\n" for e in transcript))
    (rec / "result.json").write_text(json.dumps({
        "wall_time_s": 12.5, "usage": {"input_tokens": 10, "output_tokens": 5, "cache_read_input_tokens": 100},
        "modified_existing": ["pkg/core.py"], "new_files": ["pkg/m1.py"]}))
    (rec / "tests.json").write_text(json.dumps({"calls": [{"name": f"t{i}", "status": s}
                                                          for i, s in enumerate(statuses)]}))
    if slopgate is not None:
        (rec / "slopgate.json").write_text(json.dumps(slopgate))
    (rec / "done.json").write_text("{}")
    return rec


def _read(path: str, **kw) -> dict:
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read",
                                                          "input": {"file_path": path, **kw}}]}}


def _bash(cmd: str) -> dict:
    return {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash",
                                                          "input": {"command": cmd}}]}}


def test_missing_and_broken_submission(tmp_path):
    targets = [Target("pkg.core.a", "repo", ["x.p", "x.q", "x.r"]), Target("pkg.m0.g", "self", [])]
    chain = _chain([_turn(1, targets)])
    for i, sub in enumerate([None, "def ("]):
        assert score.called(sub, "pkg.m1", Graph()) == set()
        s = score.score_turn(chain, 1, "A", _rec(tmp_path / str(i), sub, ("fail", "fail")), Graph())
        assert (s.reuse_repo, s.reuse_self, s.pass_rate, s.resolved) == (0.0, 0.0, 0.0, False)
        assert s.reimplemented == [] and s.missing == (sub is None)


def test_reuse_none_without_targets_and_record_fields(tmp_path):
    chain = _chain([_turn(1, [Target("pkg.core.a", "repo", [])])])
    s = score.score_turn(chain, 1, "A", _rec(tmp_path / "r", "from pkg.core import a\na()\n", ("pass", "fail")),
                         Graph())
    assert (s.reuse_repo, s.reuse_self, s.recall) == (1.0, None, None)
    assert (s.pass_rate, s.resolved, s.modified_existing, s.wall_s, s.tokens) == (0.5, False, 1, 12.5, 115)


def test_reimplemented_80_percent():
    t = Target("pkg.f", "repo", list("abcde"))
    assert score.reimplemented(t, set("abcd"))
    assert not score.reimplemented(t, set("abc"))
    assert not score.reimplemented(t, set("abcde") | {"pkg.f"})


def test_reimplemented_needs_three_callees():
    assert not score.reimplemented(Target("pkg.f", "repo", ["a", "b"]), {"a", "b"})


def test_self_target_called_by_import(tmp_path):
    chain = _chain([_turn(1, [Target(COLOR, "self", [])])])
    sub = "from seaborn._core.color_mapping import color_lookup\n\ndef f(d):\n    return color_lookup(d)\n"
    s = score.score_turn(chain, 1, "A", _rec(tmp_path / "r", sub), Graph())
    assert s.reuse_self == 1.0


def test_duplicated_by_turn_cumulative():
    scores = [score.TurnScore("c1", "A", k, None, None, ["x"] if k == 2 else [], 1.0, True, None, 0, False, 0.0, 0)
              for k in range(1, 6)]
    assert score.duplicated_by_turn(scores) == [False, True, True, True, True]


def test_recall_file_level():
    rts = [ReadTarget("pkg/_core/rules.py", 10, 20, "w"), ReadTarget("pkg/other.py", 5, 6, "w")]
    assert score.recall([_bash("grep -n x pkg/_core/rules.py")], rts) == 0.5


def test_recall_read_line_range():
    rt = [ReadTarget("pkg/_core/rules.py", 100, 120, "w")]
    assert score.recall([_read("/work/pkg/_core/rules.py")], rt) == 1.0
    assert score.recall([_read("/work/pkg/_core/rules.py", offset=121, limit=50)], rt) == 0.0
    assert score.recall([_read("/work/pkg/_core/rules.py", offset=50, limit=51)], rt) == 1.0
    assert score.recall([_read("/work/pkg/_core/other_rules.py")], rt) == 0.0


def _tree(tmp_path: Path) -> Path:
    (tmp_path / "tree" / "pkg").mkdir(parents=True)
    (tmp_path / "tree" / "pkg" / "__init__.py").write_text("from pkg.core import helper\n")
    (tmp_path / "tree" / "pkg" / "core.py").write_text("def helper(x):\n    return x\n")
    return tmp_path / "tree"


def test_score_chain_graph_has_reexports_and_own_earlier_submissions(tmp_path):
    pristine = build_graph(_tree(tmp_path), "pkg")
    chain = _chain([_turn(1, [Target("pkg.core.helper", "repo", [])]),
                    _turn(2, [Target("pkg.m1.f1", "self", [])]),
                    _turn(3, [Target("pkg.m2.f2", "self", [])])])
    base = tmp_path / "runs" / "A" / "c1"
    _rec(base / "turn1", "import pkg\n\ndef f1(x):\n    return pkg.helper(x)\n")  # via the package re-export
    _rec(base / "turn2", "from pkg.m1 import *\n\ndef f2(x):\n    return f1(x)\n")  # star import of own turn 1
    _rec(base / "turn3", None)
    scores = score.score_chain(chain, "A", base, pristine)
    assert [(s.reuse_repo, s.reuse_self) for s in scores] == [(1.0, None), (None, 1.0), (None, 0.0)]
    assert "pkg.m1" not in pristine.defs  # pristine graph left untouched


def test_mechanism_blocks_and_missed(tmp_path):
    f = Target("pkg.core.helper", "repo", ["x.a", "x.b", "x.c"])
    g = Target("pkg.core.other", "repo", ["y.a", "y.b", "y.c"])
    chain = _chain([_turn(1, [f, g]), _turn(2, [])])
    reimpl = "import x, y\n\ndef f1(v):\n    return x.a(v), x.b(v), x.c(v), y.a(v), y.b(v), y.c(v)\n"
    fixed = "import y\nfrom pkg.core import helper\n\ndef f1(v):\n    return helper(v), y.a(v), y.b(v), y.c(v)\n"
    base = tmp_path / "runs" / "C" / "c1"
    _rec(base / "turn1", fixed, slopgate={"sample": 1})
    _rec(base / "turn2", "def f2(v):\n    return v\n", slopgate={"sample": 2})
    blocks = {1: [{"check": "semantic", "existing": "pkg.core.helper", "draft": reimpl}],
              2: [{"check": "clone", "existing": "pkg.core.helper", "draft": None}]}
    rows = score.mechanism(chain, base, Graph(), parse=lambda cap: blocks[cap["sample"]])
    assert rows == [
        {"chain_id": "c1", "turn": 1, "kind": "block", "check": "semantic", "existing": "pkg.core.helper",
         "fixed": True, "justified": True},
        {"chain_id": "c1", "turn": 1, "kind": "missed", "target": "pkg.core.other"},
        {"chain_id": "c1", "turn": 2, "kind": "block", "check": "clone", "existing": "pkg.core.helper",
         "fixed": False, "justified": None},
    ]


def test_cli_writes_scores_and_skips_unfinished(tmp_path, monkeypatch, capsys):
    chain = _chain([_turn(1, []), _turn(2, [])])
    chains = tmp_path / "chains" / "c1"
    chains.mkdir(parents=True)
    (chains / "chain.json").write_text(json.dumps(asdict(chain)))
    runs = tmp_path / "runs"
    for k in (1, 2):
        _rec(runs / "A" / "c1" / f"turn{k}", "x = 1\n")
    _rec(runs / "B" / "c1" / "turn1", "x = 1\n")  # turn 2 never finished
    monkeypatch.setattr(score, "DATA", tmp_path / "data")
    monkeypatch.setattr(score, "pristine_graph", lambda repo: Graph())
    score.main(["--chains", str(tmp_path / "chains"), "--runs", str(runs)])
    rows = [json.loads(line) for line in (tmp_path / "data" / "results" / "scores.jsonl").read_text().splitlines()]
    assert [(r["setup"], r["turn"]) for r in rows] == [("A", 1), ("A", 2)]
    assert (tmp_path / "data" / "results" / "mechanism.jsonl").read_text() == ""
    assert "skipping unfinished B/c1" in capsys.readouterr().err
