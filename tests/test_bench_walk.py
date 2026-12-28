import json
import random
import string
import subprocess
from pathlib import Path

import pytest

from bench.callgraph import Graph, Node
from bench.config import HI
from bench.llm import ask_json
from bench.walk import Pack, inject, start_symbol, walk

PROMPTS = Path(__file__).parent.parent / "bench" / "prompts"


def chain_graph(n=8) -> Graph:
    """m.f0 calls f1, f1 calls f2, ... one file each, so no sibling neighbors."""
    g = Graph()
    for i in range(n):
        g.nodes[f"m.f{i}"] = Node(f"m.f{i}", f"m{i}.py", i, i, f"def f{i}()", f"doc{i}", 5)
        g.edges[f"m.f{i}"] = {f"m.f{i + 1}"} if i + 1 < n else set()
    return g


def run_walk(replies, graph=None, prompts=None, exclude=frozenset()):
    it = iter(replies)

    def ask(prompt, schema):
        if prompts is not None:
            prompts.append(prompt)
        return next(it)

    return walk(graph or chain_graph(), "m.f0", ask, repo="r", round_ctx="Round 1 of 5",
                rng=random.Random(0), source_of=lambda n: f"src of {n}", exclude=exclude)


def expand_forward(menu_choice):  # menu is shuffled; tests use a one-symbol menu where possible
    return {"action": "expand", "choice": menu_choice, "reason": "x"}


def test_walk_collects_until_stop():
    p = run_walk([expand_forward(1), expand_forward(1), {"action": "stop", "reason": "x", "task_sketch": "S"}])
    assert p.symbols[0] == "m.f0" and len(p.symbols) == 3 and p.sketch == "S"


def test_walk_too_few_is_none():
    assert run_walk([{"action": "stop", "reason": "x"}]) is None


def test_walk_caps_at_hi():
    p = run_walk([{**expand_forward(1), "task_sketch": "S"}] * 10)
    assert len(p.symbols) == HI and p.sketch == "S"


def test_walk_bad_choice_is_none():
    assert run_walk([expand_forward(2)]) is None
    assert run_walk([expand_forward(0)]) is None


def test_walk_none_reply_is_none():
    assert run_walk([expand_forward(1), None]) is None


def test_menu_excludes_collected():
    prompts = []
    run_walk([expand_forward(1), {"action": "stop", "reason": "x"}], prompts=prompts)
    menu = prompts[1].split("## Menu")[1].split("## Your goal")[0]
    assert "m.f1" not in menu and "m.f0" not in menu  # f1 collected, f0 is its caller and collected
    assert "m.f2" in menu
    assert "src of m.f1" in prompts[1] and "Round 1 of 5" in prompts[1]


def test_inject_skips_used():
    g = chain_graph(4)
    pack = Pack(["m.f1"], "")
    assert inject(g, pack, {"m.f0", "m.f2"}, random.Random(0)) is None
    assert inject(g, pack, {"m.f0"}, random.Random(0)) == "m.f2"


def test_start_symbol_avoids_taken():
    assert start_symbol(chain_graph(), ["m.f0", "m.f1"], {"m.f0"}, random.Random(0)) == "m.f1"
    with pytest.raises(ValueError):
        start_symbol(chain_graph(), ["m.f0"], {"m.f0"}, random.Random(0))


FIELDS = {
    "evidence": ["repo_name", "round_ctx", "collected", "current_block", "menu", "lo", "hi"],
    "author": ["nfun"],
    "delivery": ["workdir", "requirement", "submit_to", "module"],
    "interface_note": ["rounds"],
}


@pytest.mark.parametrize("name", FIELDS)
def test_prompt_files_have_placeholders(name):
    text = (PROMPTS / f"{name}.txt").read_text()
    found = [f for _, f, _, _ in string.Formatter().parse(text) if f]
    assert set(found) == set(FIELDS[name])
    out = text.format(**{f: "X" for f in FIELDS[name]})
    # only the evidence prompt's JSON example keeps braces, as one pair
    assert (out.count("{"), out.count("}")) == ((1, 1) if name == "evidence" else (0, 0))


def ok(stdout, rc=0):
    return lambda cmd, stdin: subprocess.CompletedProcess(cmd, rc, stdout, "")


def test_ask_json_structured_output():
    seen = []

    def call(cmd, stdin):
        seen.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, json.dumps({"structured_output": {"a": 1}}), "")

    assert ask_json("p", {"type": "object"}, call=call) == {"a": 1}
    for flag in ["--output-format", "--json-schema", "--setting-sources", "--strict-mcp-config",
                 "--disable-slash-commands", "--no-session-persistence"]:
        assert flag in seen[0]
    assert "--bare" not in seen[0]


def test_ask_json_falls_back_to_result_text():
    assert ask_json("p", {}, call=ok(json.dumps({"result": '{"a": 2}'}))) == {"a": 2}


@pytest.mark.parametrize("call", [
    ok(json.dumps({"is_error": True, "structured_output": {"a": 1}})),
    ok("not json"),
    ok(json.dumps({"result": "prose"})),
    ok(json.dumps({"structured_output": {"a": 1}}), rc=1),
    ok(None, rc=-9),
])
def test_ask_json_failures_are_none(call):
    assert ask_json("p", {}, call=call) is None


def test_ask_json_prompt_goes_on_stdin():
    seen = []

    def call(cmd, stdin):
        seen.append((cmd, stdin))
        return subprocess.CompletedProcess(cmd, 0, json.dumps({"structured_output": {}}), "")

    big = "x" * (200 * 1024)
    assert ask_json(big, {}, call=call) == {}
    cmd, stdin = seen[0]
    assert stdin == big and all(big not in a for a in cmd)


def test_ask_json_container_gets_token(monkeypatch):
    import bench.llm as llm
    seen = []
    monkeypatch.setattr(llm, "run_in_container", lambda *a, **kw: seen.append(kw) or subprocess.CompletedProcess(a, 1, "", ""))
    ask_json("p", {})
    assert seen[0]["with_token"] is True


def test_ask_json_logs_usage_and_waits_out_a_usage_limit():
    limit = json.dumps({"is_error": True, "result": "You've hit your limit · resets 3am"})
    good = json.dumps({"structured_output": {"a": 1}, "total_cost_usd": 0.5, "usage": {"output_tokens": 9}})
    replies, logged, slept = iter([limit, good]), [], []
    got = ask_json("p", {}, call=lambda cmd, stdin: subprocess.CompletedProcess(cmd, 1, next(replies), ""),
                   log=logged.append, sleep=slept.append)
    assert got is None  # rc 1 on the retried call still fails; the point is the retry and the log
    import bench.llm as llm
    assert slept == [llm.LIMIT_PAUSE_S]
    assert [e["event"] for e in logged] == ["llm_call", "usage_limit_pause", "llm_call"]
    assert logged[2]["total_cost_usd"] == 0.5 and logged[2]["usage"] == {"output_tokens": 9}


@pytest.mark.parametrize("text,limit", [
    ("You've hit your session limit · resets 11am", True), ("You've hit your limit", True),
    ("You've hit your Fable limit", True), ("Usage limit reached", True), ("You've hit your team's shared budget.", True),
    ("Context limit reached", False), ("Failed to authenticate. API Error: 401", False)])
def test_is_limit_on_real_claude_code_texts(text, limit):
    import bench.llm as llm
    assert llm.is_limit({"is_error": True, "result": text}) is limit
    assert llm.is_limit({"is_error": False, "result": text}) is False


def test_is_limit_on_http_429():
    import bench.llm as llm
    assert llm.is_limit({"is_error": True, "result": "API Error", "api_error_status": 429})


def test_ask_json_logs_the_error_text():
    logged = []
    ask_json("p", {}, call=ok(json.dumps({"is_error": True, "result": "API Error: 500"}), rc=1), log=logged.append)
    assert logged[0]["error"] == "API Error: 500"


def test_walk_never_offers_excluded_symbols():
    g = chain_graph()
    g.edges["m.f0"] = {"m.f1", "m.f2"}
    prompts = []
    p = run_walk([expand_forward(1), expand_forward(1), {"action": "stop", "reason": "x", "task_sketch": "S"}],
                 graph=g, prompts=prompts, exclude={"m.f1"})
    assert p.symbols == ["m.f0", "m.f2", "m.f3"]
    assert not any("m.f1 —" in pr.split("## Menu")[-1] for pr in prompts)
