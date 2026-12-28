from pathlib import Path

import pytest

from bench.callgraph import (
    _module_name,
    Graph, Node, add_module, build_graph, calls_in, candidates, neighbors, non_builtin,
)
from bench.config import MENU_SIZE

UTIL = """\
from ._core import _helper as h
import numpy as np


def run(x):
    h()
    np.asarray(x)
    return len(x)
"""

CORE = """\
class Base:
    def run(self):
        return 1


class Child(Base):
    def go(self):
        self.run()
        super().run()


def _helper():
    a = 1
    b = 2
    c = a + b
    d = c * 2
    return d
"""


@pytest.fixture
def root(tmp_path: Path) -> Path:
    pkg = tmp_path / "pkg"
    (pkg / "tests").mkdir(parents=True)
    (pkg / "__init__.py").write_text(
        "from .util import run as public\n__all__ = ['public', 'api']\n"
        "def api():\n" + "    x = 1\n" * 6)
    (pkg / "_core.py").write_text(CORE)
    (pkg / "util.py").write_text(UTIL)
    (pkg / "tests" / "test_x.py").write_text("def test_a():\n" + "    x = 1\n" * 6)
    return tmp_path


def graph_of(files: dict[str, str]) -> Graph:
    g = Graph()
    for p, src in files.items():
        module, is_pkg = _module_name(Path(p))
        add_module(g, src, module, p, is_pkg)
    return g


def test_alias_and_relative_import():
    assert calls_in(UTIL, "pkg.util") == {"pkg._core._helper", "numpy.asarray"}


def test_chained_attribute_on_import_and_shadowing():
    src = "import numpy as np\ndef f(np):\n    np.x()\ndef g(v):\n    np.linalg.norm(v)\n    v.mean()\n    print(v)\n"
    assert calls_in(src, "m") == {"numpy.linalg.norm"}


def test_self_and_super(root):
    g = build_graph(root, "pkg")
    assert g.edges["pkg._core.Child.go"] == {"pkg._core.Base.run"}


def test_nested_function_counts_and_decorator_does_not():
    src = "import a, b\n@a.deco()\ndef f():\n    def inner():\n        b.g()\n    inner()\n"
    assert graph_of({"m.py": src}).edges["m.f"] == {"b.g"}


def test_star_import_needs_first_party_definition():
    g = graph_of({"pkg/a.py": "def helper():\n    pass\n"})
    assert calls_in("from .a import *\nhelper()\nother()\n", "pkg.b", graph=g) == {"pkg.a.helper"}
    assert calls_in("from ext import *\nhelper()\n", "pkg.b", graph=g) == set()


def test_candidates_internal_only(root):
    c = candidates(build_graph(root, "pkg"), root, "pkg")
    assert "pkg._core._helper" in c
    assert "pkg.api" not in c
    assert "pkg.public" not in c and "pkg.util.run" not in c
    assert not any("tests" in n for n in c)


def test_neighbors_capped():
    g = Graph()
    names = [f"m.f{i}" for i in range(21)]
    for i, n in enumerate(names):
        g.nodes[n] = Node(n, "m.py", i, i, "", "", 5)
    g.edges["m.f0"] = set(names[1:])
    assert len(neighbors(g, "m.f0")) == MENU_SIZE


def test_neighbors_order():
    g = graph_of({"pkg/a.py": "def c():\n    pass\ndef f():\n    c()\ndef s():\n    pass\n",
                  "pkg/b.py": "from .a import f\ndef caller():\n    f()\n"})
    assert neighbors(g, "pkg.a.f") == ["pkg.b.caller", "pkg.a.c", "pkg.a.s"]


def test_add_module(root):
    g = build_graph(root, "pkg")
    add_module(g, "from ._core import _helper\ndef n():\n    _helper()\n", "pkg.new", "pkg/new.py")
    assert "pkg.new.n" in g.nodes
    assert g.edges["pkg.new.n"] == {"pkg._core._helper"}


def test_syntax_error_file_skipped(root):
    (root / "pkg" / "broken.py").write_text("def (:\n")
    g = build_graph(root, "pkg")
    assert "pkg._core._helper" in g.nodes
    assert not any(n.startswith("pkg.broken") for n in g.nodes)


def test_non_builtin():
    assert non_builtin({"len", "numpy.asarray"}) == {"numpy.asarray"}


def test_reexport_followed_through_chain():
    g = graph_of({
        "pkg/sub/_impl.py": "def helper():\n    pass\n",
        "pkg/sub/__init__.py": "from ._impl import helper\n",
        "pkg/__init__.py": "from .sub import helper\n",
    })
    one = calls_in("from pkg.sub import helper\nhelper()\n", "pkg.x", graph=g)
    two = calls_in("import pkg\npkg.helper()\n", "pkg.x", graph=g)
    assert one == two == {"pkg.sub._impl.helper"}


def test_reexport_cycle_terminates():
    g = graph_of({"a.py": "from b import f\n", "b.py": "from a import f\n"})
    assert calls_in("from a import f\nf()\n", "c", graph=g) == {"a.f"}


def test_every_node_has_edges_entry():
    g = graph_of({"m.py": "def f():\n    pass\n"})
    assert g.edges["m.f"] == set()


OBJ = """\
class Base:
    def shared(self):
        pass


class P(Base):
    def own(self):
        pass
"""


def test_method_on_constructed_object():
    g = graph_of({"pkg/p.py": OBJ})
    src = ("from pkg.p import P\n"
           "def f():\n    x = P(1)\n    x.own()\n    x.shared()\n    x.missing()\n"
           "def g():\n    P().own()\n"
           "def h():\n    y: P = P()\n    y.own()\n")
    assert calls_in(src, "pkg.q", graph=g) == {"pkg.p.P", "pkg.p.P.own", "pkg.p.Base.shared"}


def test_method_on_object_dropped_when_rebound_or_unknown():
    g = graph_of({"pkg/p.py": OBJ})
    src = ("from pkg.p import P\nimport ext\n"
           "def f(x):\n    x = P()\n    x.own()\n"          # parameter
           "def g():\n    x = P()\n    x = ext.Q()\n    x.own()\n"  # bound twice
           "def h():\n    for x in []:\n        pass\n    x = P()\n    x.own()\n"
           "def i():\n    x = ext.Q()\n    x.own()\n"     # third-party class
           "def j():\n    x = P()\n    x.a.own()\n"       # attribute of the object
           "def k():\n    P = ext.Q\n    x = P()\n    x.own()\n")  # class name shadowed
    assert calls_in(src, "pkg.q", graph=g) - {"pkg.p.P", "ext.Q"} == set()


def test_object_methods_become_edges(root):
    g = build_graph(root, "pkg")
    add_module(g, "from ._core import Child\ndef n():\n    c = Child()\n    c.go()\n    c.run()\n",
               "pkg.new", "pkg/new.py")
    assert g.edges["pkg.new.n"] == {"pkg._core.Child", "pkg._core.Child.go", "pkg._core.Base.run"}


def test_object_type_only_from_own_scope_and_plain_locals():
    g = graph_of({"pkg/p.py": OBJ})
    src = ("from pkg.p import P\nimport ext\n"
           "def a():\n    class K:\n        x = P()\n    x.own()\n"             # class-body binding
           "def b():\n    def g():\n        x = P()\n    def h():\n        x.own()\n"  # sibling scope
           "def c():\n    x = P()\n    import x\n    x.own()\n"                 # import rebind
           "def d():\n    global x\n    x = P()\n    x.own()\n"               # module state
           "def e():\n    x = P()\n    with ext.cm() as x:\n        x.own()\n"
           "def f():\n    x = P()\n    del x\n    x.own()\n")
    assert calls_in(src, "pkg.q", graph=g) - {"pkg.p.P", "ext.cm"} == set()


def test_object_type_seen_in_closure():
    g = graph_of({"pkg/p.py": OBJ})
    src = "from pkg.p import P\ndef f():\n    x = P()\n    def h():\n        x.own()\n    h()\n"
    assert calls_in(src, "pkg.q", graph=g) == {"pkg.p.P", "pkg.p.P.own"}


def test_hidden_nodes_never_offered(root):
    g = build_graph(root, "pkg")
    g.hidden = {"pkg._core._helper", "pkg._core.Base.run"}
    assert "pkg._core._helper" not in candidates(g, root, "pkg")
    assert "pkg._core.Base.run" not in neighbors(g, "pkg._core.Child.go")
    assert "pkg._core.Base.run" in g.edges["pkg._core.Child.go"]  # still resolved for scoring


def test_too_deep_module_is_skipped(tmp_path):
    (tmp_path / "pkg").mkdir()
    (tmp_path / "pkg" / "__init__.py").write_text("")
    (tmp_path / "pkg" / "deep.py").write_text("def d():\n    x = " + "+".join(["1"] * 5000) + "\n")
    (tmp_path / "pkg" / "ok.py").write_text("import pkg.deep\ndef f():\n    pkg.deep.d()\n")
    g = build_graph(tmp_path, "pkg")
    assert g.edges["pkg.ok.f"] == {"pkg.deep.d"}
