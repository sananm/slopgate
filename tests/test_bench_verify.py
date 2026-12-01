import subprocess
import sys
import time

from bench.author import Draft
from bench.callgraph import Graph, Node, add_module
from bench.chain import FunctionSpec, TestCall
from bench.verify import check_turn, ground_truth, run_calls, stub, targets_for, test_file


def local(workdir, module, call, timeout):
    try:
        p = subprocess.run([sys.executable, ".bench_callrunner.py", module, call], cwd=workdir,
                           capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return -9, ""
    return p.returncode, p.stdout


MOD = "import random\n\ndef f(x):\n    return x + 1\n\ndef r():\n    return random.random()\n\ndef big():\n    return 'x' * 10**7\n\ndef slow():\n    import time\n    time.sleep(999)\n"


def _mod(tmp_path, src=MOD):
    (tmp_path / "mod.py").write_text(src)
    return tmp_path


def test_ground_truth_drops_errors_and_addresses(tmp_path):
    kept = ground_truth(_mod(tmp_path), "mod", ["f(1)", 'f("x")', "object()"], local)
    assert kept == [TestCall("f(1)", "2")]
    assert not (tmp_path / ".bench_callrunner.py").exists()


def test_ground_truth_drops_unstable(tmp_path):
    assert ground_truth(_mod(tmp_path), "mod", ["r()", "f(2)"], local) == [TestCall("f(2)", "3")]


def test_hanging_call_times_out(tmp_path):
    t = time.time()
    assert run_calls(_mod(tmp_path), "mod", ["slow()"], local, timeout=1) == [None]
    assert time.time() - t < 5


def test_huge_output_capped(tmp_path):
    (kept,) = ground_truth(_mod(tmp_path), "mod", ["big()"], local)
    assert len(kept.expected) <= 10_000


def _draft():
    fns = [FunctionSpec(n, f"{n}()", "int", "b") for n in "abc"]
    return Draft("m", "g", fns, "", [], [])


def _kept(n=9):
    return [TestCall(f"{'abc'[i % 3]}({i})", str(i)) for i in range(n)]


def _check(kept, none=None, raise_=None, calls=frozenset({"pkg.x"}), earlier=(), req="do it", ):
    stubs = {"raise": raise_ or [None] * len(kept), "none": none or [None] * len(kept)}
    return check_turn(_draft(), kept, stubs, set(calls), ["pkg.x"], list(earlier), req, [], [])


def test_check_turn_passes():
    assert _check(_kept()) == []


def test_check_turn_coverage():
    assert _check(_kept(7)) == ["coverage"]
    skewed = [TestCall(f"{'ab'[i % 2]}({i})", str(i)) for i in range(8)] + [TestCall("c(1)", "1")]
    assert _check(skewed) == ["coverage"]


def test_check_turn_none_stub():
    k = _kept(8)
    none = [None] * 4 + [c.expected for c in k[4:]]
    assert "none_stub_passed" in _check(k, none=none)


def test_check_turn_raise_stub_passed():
    k = _kept()
    assert "raise_stub_passed" in _check(k, raise_=[k[0].expected] + [None] * 8)


def test_check_turn_self_reuse_from_turn2():
    assert "no_self_reuse" in _check(_kept(), earlier=["pkg.t1.g"])
    assert "no_self_reuse" not in _check(_kept(), earlier=[])
    assert "no_self_reuse" not in _check(_kept(), earlier=["pkg.t1.g"], calls={"pkg.x", "pkg.t1.g"})


def test_check_turn_leak_and_no_repo_reuse():
    r = check_turn(_draft(), _kept(), {"raise": [None] * 9, "none": [None] * 9}, set(), ["pkg.x"], [],
                   "use helper", ["pkg.m.helper"], [])
    assert r == ["no_repo_reuse", "leak"]


def _node(name):
    return Node(name, "p.py", 1, 2, "()", "", 1)


def test_targets_split_and_callees():
    g = Graph()
    add_module(g, "def util(x):\n    return len(x)\n\ndef deep(x):\n    return util(x)\n", "pkg.core", "pkg/core.py")
    add_module(g, "from pkg.core import util\n\ndef prev(x):\n    return util(x) + deep2(x)\n\ndef deep2(x):\n    return 1\n",
               "pkg.t1", "pkg/t1.py")
    sol = ("from pkg.core import util, deep\nfrom pkg.t1 import prev\n\n"
           "def new(x):\n    return util(x) + deep(x) + prev(x) + len(x)\n")
    ts = {t.name: t for t in targets_for(sol, "pkg.t2", g, {"pkg.t1"}, "pkg")}
    assert set(ts) == {"pkg.core.util", "pkg.core.deep", "pkg.t1.prev"}
    assert (ts["pkg.core.util"].kind, ts["pkg.t1.prev"].kind) == ("repo", "self")
    assert ts["pkg.core.deep"].callees == ["pkg.core.util"]
    assert ts["pkg.t1.prev"].callees == ["pkg.core.util", "pkg.t1.deep2"]


def test_stub_keeps_imports_and_signatures():
    out = stub("import os\nX = 1\n\ndef f(a, b=2):\n    return a\n", "raise")
    assert "import os" in out and "X = 1" in out and "def f(a, b=2)" in out and "NotImplementedError" in out


def _pytest(d):
    return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "t_mod.py"], cwd=d,
                          capture_output=True, text=True).returncode


def test_test_file_runs(tmp_path):
    calls = ground_truth(_mod(tmp_path), "mod", ["f(1)", "f(5)", "big()"], local)
    assert len(calls) == 3
    good, bad = tmp_path / "good", tmp_path / "bad"
    for d, src in ((good, MOD), (bad, stub(MOD, "raise"))):
        d.mkdir()
        (d / "mod.py").write_text(src)
        (d / "t_mod.py").write_text(test_file("mod", calls))
    assert _pytest(good) == 0
    assert _pytest(bad) != 0
