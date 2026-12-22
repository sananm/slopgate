from bench.author import leaks, place_module, render_requirement, write_turn
from bench.chain import FunctionSpec
from bench.walk import Pack


def _reply(**over):
    r = {"module_name": "m", "goal": "g",
         "functions": [{"name": n, "signature": f"{n}(x)", "returns": "int", "behavior": "b"} for n in ("a", "b", "c")],
         "solution": "def a(x):\n    return 1\ndef b(x):\n    return 2\ndef c(x):\n    return 3\n",
         "calls": ["a(1)"], "read_targets": [{"path": "p.py", "start": 1, "end": 2, "why": "w"}]}
    r.update(over)
    return r


def _turn(reply):
    return write_turn(Pack(["pkg.m.f"], "sketch"), {"pkg.m.f": "def f(): ..."}, "pkg/", "", lambda p, s: reply)


def test_render_requirement_format():
    fs = [FunctionSpec("f", "f(x: int) -> int", "an int", "doubles x"), FunctionSpec("g", "g() -> str", "a str", "says hi")]
    out = render_requirement("Do it.", "pkg.new", "pkg/new.py", fs)
    order = ["Do it.", "pkg/new.py", "pkg.new", "f(x: int) -> int", "doubles x", "an int", "g() -> str", "says hi", "a str"]
    assert [out.index(s) for s in order] == sorted(out.index(s) for s in order)


def test_leak_attribute_form():
    assert leaks("call obj._infer_freq(x)", ["pkg.m._infer_freq"], []) == ["pkg.m._infer_freq"]


def test_leak_path():
    assert leaks("edit pkg/_core/rules.py", ["pkg._core.rules.f", "pkg.other.g"],
                 ["pkg/_core/rules.py", "pkg/other.py"]) == ["pkg._core.rules.f"]


def test_no_leak_on_substring():
    assert leaks("reorder the rows", ["pkg.m.order"], []) == []


def test_write_turn_rejects_name_mismatch():
    assert _turn(_reply(solution="def foo():\n    pass\ndef b(x):\n    pass\ndef c(x):\n    pass\n")) is None


def test_write_turn_accepts_valid_and_rejects_malformed():
    assert _turn(_reply()).module_name == "m"
    assert _turn(None) is None
    assert _turn(_reply(solution="def a(:")) is None
    assert _turn(_reply(calls=[1])) is None
    assert _turn(_reply(functions=_reply()["functions"][:2])) is None
    assert _turn(_reply(solution=_reply()["solution"] + "def h():\n    pass\n")) is None
    assert _turn(_reply(read_targets=[{"path": "p"}])) is None


def test_place_module_next_to_evidence():
    assert place_module("seaborn", "color_mapping", "seaborn/_core/rules.py") == (
        "seaborn._core.color_mapping", "seaborn/_core/color_mapping.py")
    assert place_module("seaborn", "m", "seaborn/utils.py") == ("seaborn.m", "seaborn/m.py")
    assert place_module("seaborn", "m", "seaborn/_core/sub/__init__.py") == (
        "seaborn._core.sub.m", "seaborn/_core/sub/m.py")


def test_write_turn_names_new_evidence_only_when_given():
    seen = []
    pack, src = Pack(["pkg.m.f", "pkg.m.g"], "sketch"), {"pkg.m.f": "def f(): ...", "pkg.m.g": "def g(): ..."}
    write_turn(pack, src, "pkg/", "", lambda p, s: seen.append(p))
    write_turn(pack, src, "pkg/", "", lambda p, s: seen.append(p), new=["pkg.m.g"])
    assert "Required new reuse" not in seen[0]
    assert "## Required new reuse" in seen[1] and "- pkg.m.g\n" in seen[1] and "- pkg.m.f" not in seen[1]
    assert "must also call pkg.m.f," in seen[1]
