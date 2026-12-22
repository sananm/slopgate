import json
import subprocess
import tarfile
from pathlib import Path

import pytest

from bench import run
from bench.chain import Chain, FunctionSpec, TestCall, Turn

OK = json.dumps({"type": "result", "subtype": "success", "is_error": False, "num_turns": 3,
                 "usage": {"input_tokens": 10, "output_tokens": 5}, "result": "done"})
LIMIT = json.dumps({"type": "result", "subtype": "success", "is_error": True, "result": "Claude AI usage limit reached"})


def _chain() -> Chain:
    turns = [Turn(k, f"pkg.m{k}", f"pkg/m{k}.py", f"goal {k}",
                  [FunctionSpec(f"f{k}{c}", f"def f{k}{c}(x, y=None)", f"list of {k}{c}", f"does {k}{c}") for c in "ab"],
                  f"requirement {k}", [], [], [TestCall(f"f{k}a(1)", "1"), TestCall(f"f{k}b(2)", "2")], [], "")
             for k in range(1, 6)]
    return Chain("c1", "seaborn", "abc123", 7, "author-model", 1, turns)


def _git(work, *args):
    subprocess.run(["git", "-C", str(work), *args], check=True, capture_output=True, env=run._GIT_ENV)


@pytest.fixture
def tree(tmp_path, monkeypatch):
    base = tmp_path / "base"
    (base / "pkg").mkdir(parents=True)
    (base / "pkg" / "__init__.py").write_text("")
    (base / "pkg" / "core.py").write_text("X = 1\n")
    (base / ".gitignore").write_text("pkg/_version.py\n")
    _git(base, "init", "-q")
    _git(base, "add", "-A")
    _git(base, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "init")
    (base / "pkg" / "_version.py").write_text("v = 1\n")  # gitignored generated file
    cache = tmp_path / "data" / "cache" / "seaborn"
    cache.mkdir(parents=True)
    (cache / "embeddings.json").write_text("{}")
    monkeypatch.setattr(run, "DATA", tmp_path / "data")
    monkeypatch.setattr(run, "base_tree", lambda repo: base)
    return base


class Fake:
    """Agent sessions follow `script` (one entry per session: a function of (work, k) returning stdout)."""

    def __init__(self, script):
        self.script, self.agent, self.tests, self.agy = list(script), [], [], []

    def __call__(self, repo, work, out, cmd, *, timeout, env=None, with_token=False, with_agy=False):
        if "--version" in cmd:
            assert not with_token and with_agy == (cmd[0] == "agy")
            return subprocess.CompletedProcess(cmd, 0, f"{cmd[0]} 1.0\n", "")
        if "claude" in cmd:
            assert with_token and cmd[:2] == ["timeout", str(run.AGENT_WALL_CLOCK_S)]
            assert "BENCH_NO_INSTALL" not in env  # agent sessions keep the editable install
            k = int(cmd[cmd.index("-p") + 1].split("pkg/m")[1][0])
            self.agent.append(k)
            self.agy.append(with_agy)
            return subprocess.CompletedProcess(cmd, 0, self.script.pop(0)(work, k), "")
        assert "pytest" in cmd and not with_token and not with_agy and env == {"BENCH_NO_INSTALL": "1"}
        test = Path(cmd[-1].replace("/out", str(out)))
        self.tests.append(test.name)
        names = [line[4:].split("(")[0] for line in test.read_text().splitlines() if line.startswith("def test_")]
        good = "GOOD" in next(work.glob("pkg/m*.py")).read_text() if list(work.glob("pkg/m*.py")) else False
        cases = "".join(f'<testcase name="{n}">' + ("" if good else '<failure message="assert 0 == 1"/>')
                        + "</testcase>" for n in names)
        (out / "junit.xml").write_text(f"<testsuites><testsuite>{cases}</testsuite></testsuites>")
        return subprocess.CompletedProcess(cmd, 0 if good else 1, "", "")


def _submit(work, k):
    (work / f"pkg/m{k}.py").write_text("GOOD = 1\n")
    (work / "pkg.egg-info").mkdir(exist_ok=True)
    (work / "pkg.egg-info" / "PKG-INFO").write_text("x")
    return OK + "\n"


def test_prompt_setups():
    chain = _chain()
    a, b, c = (run.render_prompt(chain, 3, s) for s in "ABC")
    for k in (1, 2):
        assert "def f%da(x, y=None)" % k in b and "def f%da" % k not in a and "def f%da" % k not in c
    assert "### Round 1 – `pkg.m1`" in b and " - Returns: list of 2b" in b and "def f3a" not in b
    assert "/work/pkg/m3.py" in a and "requirement 3" in a
    assert a == c
    assert len({run.render_prompt(chain, 1, s) for s in "ABC"}) == 1
    assert run.interface_note([]) == ""


def test_workspace_setups(tree, tmp_path):
    for s in "ABC":
        run.setup_workspace(_chain(), s, tmp_path / s)
    assert not (tmp_path / "A" / ".claude").exists() and not (tmp_path / "B" / ".claude").exists()
    assert json.loads((tmp_path / "C" / ".claude" / "settings.json").read_text()) == json.loads(run.SLOPGATE_SETTINGS)
    assert (tmp_path / "C" / ".git" / "slopgate" / "embeddings.json").exists()
    assert (tmp_path / "A" / "pkg" / "_version.py").exists()


def test_settings_match_slopgate_install(tmp_path, monkeypatch):
    cli = pytest.importorskip("slopgate.cli", reason="slopgate not installed in this venv")

    def no_model():  # stop install after it writes the settings: no model download in a unit test
        raise RuntimeError("skipped")

    monkeypatch.setattr(cli, "default_embed", no_model)
    cli.install(tmp_path)
    assert (tmp_path / ".claude" / "settings.json").read_text() == run.SLOPGATE_SETTINGS


def _done(root, k):
    return root / "C" / "c1" / f"turn{k}" / "done.json"


def test_full_chain_records(tree, tmp_path):
    root, chain = tmp_path / "runs", _chain()
    fake = Fake([_submit] * 5)
    run.run_chain(chain, "C", root, fake, {"claude_version": "1", "agy_version": "2"})
    assert fake.agent == [1, 2, 3, 4, 5] and fake.agy == [True] * 5
    out = root / "C" / "c1" / "turn2"
    result = json.loads((out / "result.json").read_text())
    assert result["num_turns"] == 3 and result["usage"]["output_tokens"] == 5
    assert result["versions"]["repo_sha"] == "abc123" and result["versions"]["agent_model"] == run.AGENT_MODEL
    assert result["versions"]["agy_version"] == "2" and result["versions"]["slopgate_sha"]
    assert result["new_files"] == ["pkg/m2.py"] and result["modified_existing"] == []
    assert result["excluded_paths"] == ["pkg.egg-info/PKG-INFO"]
    turn1 = root / "C" / "c1" / "turn1"
    assert json.loads((turn1 / "result.json").read_text())["new_files"] == ["pkg/m1.py"]
    assert ".claude" not in (turn1 / "diff.patch").read_text()
    assert "pkg/m2.py" in (out / "diff.patch").read_text() and "egg-info" not in (out / "diff.patch").read_text()
    assert [c["status"] for c in json.loads((out / "tests.json").read_text())["calls"]] == ["pass", "pass"]
    assert (out / "submission.py").read_text() == "GOOD = 1\n"
    assert "rounds" in json.loads((out / "slopgate.json").read_text())
    assert not list(root.rglob("*.tmp")) and not list(root.rglob("*.tar"))


def test_usage_limit_reruns_from_snapshot(tree, tmp_path):
    seen, root, slept, logged = [], tmp_path / "runs", [], []

    def limited(work, k):
        seen.append((work / "pkg" / "core.py").read_text())
        with tarfile.open(root / "A" / "c1" / f"pre_turn{k}.tar") as t:
            assert {"./.git/HEAD", "./pkg/_version.py"} <= set(t.getnames())
        (work / "pkg" / "core.py").write_text("EDITED\n")
        return LIMIT + "\n"

    def ok(work, k):
        seen.append((work / "pkg" / "core.py").read_text())
        return _submit(work, k)

    fake = Fake([limited, ok, ok, ok, ok, ok])
    run.run_chain(_chain(), "A", root, fake, {}, sleep=slept.append, log=logged.append)
    assert seen[:2] == ["X = 1\n", "X = 1\n"]
    assert fake.agent == [1, 1, 2, 3, 4, 5] and slept == [run.PAUSE_S]
    assert [e["turn"] for e in logged] == [1]
    assert json.loads((root / "A" / "c1" / "turn1" / "result.json").read_text())["exit_code"] == 0
    assert "core.py" not in (root / "A" / "c1" / "turn1" / "diff.patch").read_text()


def test_resume_skips_done_turns(tree, tmp_path):
    root, chain = tmp_path / "runs", _chain()

    def crash(work, k):
        (work / "pkg" / "core.py").write_text("CRASH LEFTOVER\n")
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        run.run_chain(chain, "C", root, Fake([_submit, _submit, crash]), {})
    assert [_done(root, k).exists() for k in range(1, 6)] == [True, True, False, False, False]
    fake = Fake([_submit] * 3)
    run.run_chain(chain, "C", root, fake, {})
    assert fake.agent == [3, 4, 5]
    assert (root / "C" / "c1" / "work" / "pkg" / "core.py").read_text() == "X = 1\n"


def test_missing_submission_recorded(tree, tmp_path):
    root = tmp_path / "runs"
    fake = Fake([lambda w, k: OK + "\n"] * 5)
    run.run_chain(_chain(), "B", root, fake, {})
    assert fake.agy == [False] * 5
    out = root / "B" / "c1" / "turn1"
    assert not (out / "submission.py").exists()
    assert {c["status"] for c in json.loads((out / "tests.json").read_text())["calls"]} == {"fail"}
    assert (out / "done.json").exists() and fake.tests == []


def test_test_statuses(tree, tmp_path):
    chain = _chain()
    work = tmp_path / "w"
    run.setup_workspace(chain, "A", work)
    (work / "pkg" / "m1.py").write_text("")

    def launch(repo, w, out, cmd, *, timeout, env=None, with_token=False, with_agy=False):
        (out / "junit.xml").write_text('<testsuite><testcase name="test_call_0"><failure message="ValueError: x"/>'
                                       '</testcase></testsuite>')
        return subprocess.CompletedProcess(cmd, 1, "", "")

    calls = run._run_tests(chain, chain.turns[0], work, launch)["calls"]
    assert [c["status"] for c in calls] == ["error", "error"]  # raised; not run


def test_is_usage_limit():
    res = {"exit_code": 1, "stderr_tail": ""}
    assert run.is_usage_limit(res, [json.loads(LIMIT)])
    assert not run.is_usage_limit(res, [json.loads(OK)])
    assert not run.is_usage_limit(res, [{"type": "result", "is_error": False, "result": "added a rate limit"}])
    assert run.is_usage_limit({"exit_code": 1, "stderr_tail": "API Error: rate_limit_error"}, [])
    for text in ("5-hour limit reached ∙ resets 3pm", "Weekly limit reached ∙ resets Mon", "Opus weekly limit reached",
                 "You've hit your limit · resets 3pm"):
        assert run.is_usage_limit(res, [{"type": "result", "is_error": True, "result": text}]), text
    assert not run.is_usage_limit({"exit_code": -9, "stderr_tail": ""}, [])


def test_is_broken_session():
    res, err = {"exit_code": 1, "stderr_tail": ""}, {"type": "result", "is_error": True}
    tool = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read", "input": {}}]}}
    assert run.is_broken_session(res, [{**err, "result": "Invalid API key · Please run /login"}, ], True)
    assert run.is_broken_session(res, [tool, {**err, "result": "OAuth token has expired"}], True)
    assert run.is_broken_session(res, [{**err, "result": "API Error: 500"}], False)  # no tool use, no submission
    assert not run.is_broken_session(res, [tool, {**err, "result": "API Error: 500"}], False)
    assert not run.is_broken_session(res, [{**err, "result": "API Error: 500"}], True)
    assert not run.is_broken_session(res, [json.loads(OK)], False)  # a clean session that submitted nothing is scored
    assert run.is_broken_session({"exit_code": 1, "stderr_tail": "Not logged in"}, [], False)
    assert not run.is_broken_session({"exit_code": 124, "stderr_tail": ""}, [], False)


def test_broken_session_halts_without_records(tree, tmp_path):
    root = tmp_path / "runs"
    auth = json.dumps({"type": "result", "is_error": True, "result": "Invalid API key · Please run /login"})
    with pytest.raises(RuntimeError, match="auth"):
        run.run_chain(_chain(), "A", root, Fake([lambda w, k: auth + "\n"]), {})
    assert not (root / "A" / "c1" / "turn1").exists() and (root / "A" / "c1" / "pre_turn1.tar").exists()


def test_cli_needs_token(monkeypatch, tmp_path):
    import bench.build as b
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    for main, argv in ((run.main, ["--chains", str(tmp_path)]),
                       (b.main, ["--repo", "seaborn", "--chains", "1", "--seed", "1"])):
        with pytest.raises(SystemExit, match="CLAUDE_CODE_OAUTH_TOKEN is not set"):
            main(argv)


def test_slopgate_capture(tmp_path):
    (tmp_path / ".git" / "slopgate").mkdir(parents=True)
    (tmp_path / ".git" / "slopgate" / "rounds.json").write_text('{"t": {"round": 1}}')
    events = [{"type": "system", "subtype": "init"},
              {"type": "user", "message": {"content": [{"type": "text", "text": "Stop hook feedback:\nblocked"}]}},
              {"type": "system", "subtype": "hook_response", "output": "slopgate: 1 copies (running unsandboxed)"}]
    cap = run.slopgate_capture(tmp_path, events)
    assert cap["rounds"] == {"t": {"round": 1}} and cap["unsandboxed"]
    assert [h["event"] for h in cap["hook_outputs"]] == [1, 2]


def test_tool_versions_mount_agy_only_for_agy():
    assert run.tool_versions(Fake([]), "seaborn") == {"claude_version": "claude 1.0", "agy_version": "agy 1.0"}


_SAMPLE = Path(__file__).parent / "fixtures" / "slopgate_block"  # a real setup C session: Write, Edit, block, fix


def _sample_capture(tmp_path):
    state = tmp_path / ".git" / "slopgate"
    state.mkdir(parents=True)
    for f in ("stats.jsonl", "rounds.json"):
        (state / f).write_text((_SAMPLE / f).read_text())
    return run.slopgate_capture(tmp_path, run._events((_SAMPLE / "transcript.jsonl").read_text()))


def test_capture_keeps_files_as_written_at_each_block(tmp_path):
    cap = _sample_capture(tmp_path)
    (event, files), = cap["drafts"].items()  # one block in the sample
    text = files["seaborn/lumi.py"]  # Write of the imports, then the Edit that added the copy
    assert text.startswith("import numpy as np\nimport matplotlib as mpl\n\n\ndef relative_luminance(color):")
    assert text.rstrip().endswith("return lum")


def test_parse_slopgate_blocks_on_real_sample(tmp_path):
    blocks = run.parse_slopgate_blocks(_sample_capture(tmp_path))
    assert len(blocks) == 1
    b = blocks[0]
    assert {k: b[k] for k in ("round", "check", "new", "existing", "duration_s", "unsandboxed")} == {
        "round": 1, "check": "copy", "new": "seaborn.lumi.relative_luminance",
        "existing": "seaborn.utils.relative_luminance", "duration_s": 1.46, "unsandboxed": True}
    assert "def relative_luminance(color):" in b["draft"]


def test_parse_slopgate_blocks_all_kinds():
    reason = ("Stop hook feedback:\n"
              "pkg/a.py:3 A.f is a copy of\n  pkg/b.py:9 B.f.\n  Move it to a shared helper and call that from both.\n\n"
              "pkg/a.py:7 g is pkg/__init__.py:2\n  h with different constants (1 vs 2). Add a parameter to\n"
              "  h instead of copying it.\n\n"
              "pkg/a.py:12 k reimplements pkg/c.py:4 m\n  (identical on 50 generated inputs). Delete k (3 lines)\n"
              "  and call m.\n\n"
              "question: pkg/a.py:20 q\n  looks like pkg/d.py:1 r (and 2 copies of it).\n"
              "  Reuse it or share a helper with it, or reply with why the new one is different.\n\n"
              "note: pkg/a.py:30 w only forwards to x and has at most one call site found by name.")
    cap = {"stats": ['{"round": 2, "seconds": 3.5}'],
           "drafts": {"1": {"pkg/b.py": "other"}},
           "hook_outputs": [{"event": 1, "type": "user", "subtype": None, "text": reason},
                            {"event": 2, "type": "system", "subtype": "informational",
                             "text": "Stop says: slopgate: 1 copies"}]}
    blocks = run.parse_slopgate_blocks(cap)
    assert [(b["check"], b["new"], b["existing"]) for b in blocks] == [
        ("copy", "pkg.a.A.f", "pkg.b.B.f"), ("near", "pkg.a.g", "pkg.h"),
        ("reinvention", "pkg.a.k", "pkg.c.m"), ("question", "pkg.a.q", "pkg.d.r")]
    assert all(b["round"] == 2 and b["duration_s"] == 3.5 and b["unsandboxed"] is False and b["draft"] is None
               for b in blocks)


def test_parse_slopgate_blocks_no_block_and_unknown_text():
    allowed = {"stats": ['{"round": 1, "seconds": 1}'], "drafts": {}, "hook_outputs": [
        {"event": 3, "type": "system", "subtype": "informational", "text": "Stop says: slopgate: 0 copies"}]}
    assert run.parse_slopgate_blocks(allowed) == []
    odd = {"stats": [], "drafts": {}, "hook_outputs": [
        {"event": 1, "type": "user", "subtype": None, "text": "Stop hook feedback:\nsomething new"}]}
    with pytest.raises(ValueError, match="something new"):
        run.parse_slopgate_blocks(odd)


def test_workspace_c_keeps_repo_claude_dir(tree, tmp_path):
    (tree / ".claude" / "skills").mkdir(parents=True)  # xarray ships .claude/skills/
    (tree / ".claude" / "skills" / "s.md").write_text("x")
    (tree / ".gitignore").write_text("pkg/_version.py\n.claude/\n")  # and ignores .claude/
    run.setup_workspace(_chain(), "C", tmp_path / "C")
    assert (tmp_path / "C" / ".claude" / "skills" / "s.md").exists()
    assert (tmp_path / "C" / ".claude" / "settings.json").exists()
