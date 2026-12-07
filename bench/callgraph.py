"""Static call graph over a package, using stdlib ``ast`` only (nothing is imported or run).

Resolution is by name and deliberately conservative: a wrong edge is worse than a
missing one, so anything that cannot be resolved is dropped. Rules:

- Nodes are module-level functions and methods (including methods of nested classes).
  Names are dotted: ``pkg._core.Child.go``. Functions nested in functions are not nodes.
- Calls inside nested functions/lambdas count for the enclosing top-level function.
- Decorator expressions are never scanned, so their calls count for nobody.
- A bare name resolves through imports (``from x import y``, ``import x as z``,
  relative imports) or a module-level def/class. A name that is both, or imported
  from two places, is ambiguous and dropped. A name bound locally (parameter,
  assignment, loop target, ...) in the enclosing function is dropped.
- ``from m import *`` resolves a bare name to ``m.name`` only if ``m`` is first-party
  (present in the graph) and defines that name at module level.
- ``alias.attr...`` on an imported name keeps the imported dotted path
  (``np.linalg.norm`` -> ``numpy.linalg.norm``). Calls on arbitrary values are dropped.
- ``self.m`` / ``cls.m`` and ``super().m`` resolve to the first class in a
  depth-first walk of the enclosing class and its first-party bases that defines
  ``m`` (``super`` skips the class itself). Only the first parameter of a
  non-static method counts as self/cls.
- ``Class(...)`` resolves to the class's dotted name, not its ``__init__``.
- ``x.m`` resolves like ``self.m`` on a first-party class ``C`` when ``x`` is bound exactly
  once in the enclosing function, by ``x = C(...)`` (or ``x: T = C(...)``), and is not a
  parameter. ``C(...).m`` resolves the same way. Objects from arguments, returns or
  attributes stay unresolved.
- Builtins called by bare name never appear. Re-exports are followed: ``X.name`` with
  ``X`` a first-party module whose import table binds ``name`` to exactly one target
  resolves to that target, repeatedly, with a cycle guard. Re-exports only registered
  after a class's bases were resolved are not seen for those bases.
"""

import ast
import builtins
from dataclasses import dataclass, field
from pathlib import Path

from bench.config import MENU_SIZE


@dataclass
class Node:
    name: str
    path: str
    start: int
    end: int
    signature: str
    doc: str
    n_stmts: int


@dataclass
class Graph:
    nodes: dict[str, Node] = field(default_factory=dict)
    edges: dict[str, set[str]] = field(default_factory=dict)
    # class qualname -> (resolved base names, method names)
    classes: dict[str, tuple[list[str], set[str]]] = field(default_factory=dict)
    # module -> module-level def/class names (for `import *`)
    defs: dict[str, set[str]] = field(default_factory=dict)
    # module -> its import table (name -> dotted targets), for following re-exports
    imports: dict[str, dict[str, set[str]]] = field(default_factory=dict)
    # nodes never offered as a start symbol or walk step (vendored code); still resolved and scored
    hidden: set[str] = field(default_factory=set)


_FUNCS = (ast.FunctionDef, ast.AsyncFunctionDef)


def non_builtin(names: set[str]) -> set[str]:
    return {n for n in names if not hasattr(builtins, n)}


def _module_name(rel: Path) -> tuple[str, bool]:
    parts = list(rel.with_suffix("").parts)
    is_pkg = parts[-1] == "__init__"
    return ".".join(parts[:-1] if is_pkg else parts), is_pkg


class _Resolver:
    def __init__(self, graph: Graph, module: str, is_pkg: bool, tree: ast.Module):
        self.graph, self.module = graph, module
        self.imports: dict[str, set[str]] = {}
        self.stars: list[str] = []
        self.local = {s.name for s in tree.body if isinstance(s, (*_FUNCS, ast.ClassDef))}
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                for a in n.names:
                    self.imports.setdefault(a.asname or a.name.split(".")[0], set()).add(
                        a.name if a.asname else a.name.split(".")[0])
            elif isinstance(n, ast.ImportFrom):
                base = self._from_base(n, is_pkg)
                for a in n.names if base else []:
                    if a.name == "*":
                        self.stars.append(base)
                    else:
                        self.imports.setdefault(a.asname or a.name, set()).add(f"{base}.{a.name}")

    def _from_base(self, n: ast.ImportFrom, is_pkg: bool) -> str:
        if not n.level:
            return n.module or ""
        parts = self.module.split(".")
        if not is_pkg:
            parts = parts[:-1]
        if n.level - 1 > len(parts):
            return ""
        parts = parts[: len(parts) - (n.level - 1)]
        return ".".join(parts + ([n.module] if n.module else []))

    def follow(self, name: str) -> str:
        seen: set[str] = set()
        while name not in self.graph.nodes and name not in self.graph.classes and name not in seen:
            seen.add(name)
            mod, _, last = name.rpartition(".")
            targets = self.graph.imports.get(mod, {}).get(last, ())
            if last in self.graph.defs.get(mod, ()) or len(targets) != 1:
                break
            (name,) = targets
        return name

    def bare(self, name: str) -> str | None:
        cands = set(self.imports.get(name, ()))
        if name in self.local:
            cands.add(f"{self.module}.{name}")
        if not cands:
            cands = {f"{m}.{name}" for m in self.stars if name in self.graph.defs.get(m, ())}
        return self.follow(cands.pop()) if len(cands) == 1 else None

    def method(self, cls: str, name: str, skip_self: bool = False) -> str | None:
        seen: set[str] = set()

        def walk(c: str, skip: bool) -> str | None:
            if c in seen or c not in self.graph.classes:
                return None
            seen.add(c)
            bases, methods = self.graph.classes[c]
            if not skip and name in methods:
                return f"{c}.{name}"
            return next((r for b in bases if (r := walk(b, False))), None)

        return walk(cls, skip_self)

    def call(self, f: ast.expr, cls: str | None, selfname: str | None, loc: set[str],
             types: dict[str, str] | None = None) -> str | None:
        if isinstance(f, ast.Name):
            return None if f.id in loc else self.bare(f.id)
        if not isinstance(f, ast.Attribute):
            return None
        chain, v = [], f
        while isinstance(v, ast.Attribute):
            chain.append(v.attr)
            v = v.value
        chain.reverse()
        if isinstance(v, ast.Call):  # super().m
            s = v.func
            if (cls and len(chain) == 1 and isinstance(s, ast.Name) and s.id == "super"
                    and "super" not in loc and "super" not in self.imports):
                return self.method(cls, chain[0], skip_self=True)
            c = self.call(s, cls, selfname, loc, types) if len(chain) == 1 else None
            return self.method(c, chain[0]) if c in self.graph.classes else None
        if not isinstance(v, ast.Name):
            return None
        if cls and selfname and v.id == selfname:
            return self.method(cls, chain[0]) if len(chain) == 1 else None
        if v.id in loc:
            t = (types or {}).get(v.id)
            return self.method(t, chain[0]) if t and len(chain) == 1 else None
        base = self.bare(v.id)
        if base is None or base in self.graph.nodes:
            return None
        if base in self.graph.classes:
            return self.method(base, chain[0]) if len(chain) == 1 else None
        return self.follow(base + "." + ".".join(chain))


def _locals(fn: ast.AST) -> set[str]:
    out: set[str] = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            out.add(n.id)
        elif isinstance(n, ast.arg):
            out.add(n.arg)
        elif isinstance(n, (*_FUNCS, ast.ClassDef)) and n is not fn:
            out.add(n.name)
        elif isinstance(n, ast.ExceptHandler) and n.name:
            out.add(n.name)
        elif isinstance(n, (ast.MatchAs, ast.MatchStar)) and n.name:
            out.add(n.name)
        elif isinstance(n, ast.MatchMapping) and n.rest:
            out.add(n.rest)
    return out


def _own_scope(fn: ast.AST):
    """Nodes of `fn` outside nested functions, lambdas and class bodies."""
    todo = list(ast.iter_child_nodes(fn))
    while todo:
        n = todo.pop()
        yield n
        if not isinstance(n, (*_FUNCS, ast.Lambda, ast.ClassDef)):
            todo.extend(ast.iter_child_nodes(n))


def _typed(fn: ast.AST, r: _Resolver, cls: str | None, selfname: str | None, loc: set[str]) -> dict[str, str]:
    """Locals bound exactly once in `fn`, by `name = FirstPartyClass(...)`: name -> class."""
    stores: dict[str, int] = {}
    other: set[str] = set()
    for n in ast.walk(fn):
        if isinstance(n, ast.Name) and isinstance(n.ctx, (ast.Store, ast.Del)):
            stores[n.id] = stores.get(n.id, 0) + 1
        elif isinstance(n, ast.arg):
            other.add(n.arg)
        elif isinstance(n, (*_FUNCS, ast.ClassDef, ast.ExceptHandler, ast.MatchAs, ast.MatchStar)) and n is not fn:
            other.add(n.name)
        elif isinstance(n, ast.MatchMapping):
            other.add(n.rest)
        elif isinstance(n, (ast.Import, ast.ImportFrom)):
            other.update(a.asname or a.name.split(".")[0] for a in n.names)
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            other.update(n.names)
    out: dict[str, str] = {}
    for n in _own_scope(fn):
        tgt = n.targets[0] if isinstance(n, ast.Assign) and len(n.targets) == 1 else getattr(n, "target", None)
        if (isinstance(n, (ast.Assign, ast.AnnAssign)) and isinstance(tgt, ast.Name)
                and isinstance(n.value, ast.Call) and stores[tgt.id] == 1 and tgt.id not in other):
            c = r.call(n.value.func, cls, selfname, loc)
            if c in r.graph.classes:
                out[tgt.id] = c
    return out


class _Scan(ast.NodeVisitor):
    """Collects resolved calls overall and per top-level function/method."""

    def __init__(self, r: _Resolver):
        self.r = r
        self.cls: list[str] = []
        self.depth = 0
        self.unit: str | None = None
        self.loc: set[str] = set()
        self.selfname: str | None = None
        self.types: dict[str, str] = {}
        self.all: set[str] = set()
        self.by_unit: dict[str, set[str]] = {}

    def _visit_skipping_decorators(self, node: ast.AST) -> None:
        for fld, val in ast.iter_fields(node):
            if fld == "decorator_list":
                continue
            for item in val if isinstance(val, list) else [val]:
                if isinstance(item, ast.AST):
                    self.visit(item)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        if self.depth:  # class inside a function: its own self is unknown
            saved, self.selfname = self.selfname, None
            self._visit_skipping_decorators(node)
            self.selfname = saved
        else:
            self.cls.append(node.name)
            self._visit_skipping_decorators(node)
            self.cls.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if self.depth:
            self.depth += 1
            self._visit_skipping_decorators(node)
            self.depth -= 1
            return
        prefix = ".".join([self.r.module, *self.cls])
        static = any(isinstance(d, ast.Name) and d.id == "staticmethod" for d in node.decorator_list)
        args = node.args.posonlyargs + node.args.args
        self.unit, self.loc = f"{prefix}.{node.name}", _locals(node)
        self.selfname = args[0].arg if self.cls and args and not static else None
        self.types = _typed(node, self.r, prefix if self.cls else None, self.selfname, self.loc)
        self.depth = 1
        self._visit_skipping_decorators(node)
        self.depth, self.unit, self.loc, self.selfname, self.types = 0, None, set(), None, {}

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node: ast.Call) -> None:
        name = self.r.call(node.func, ".".join([self.r.module, *self.cls]) if self.cls else None,
                           self.selfname, self.loc, self.types)
        if name and name.split(".")[0] != "builtins":
            self.all.add(name)
            if self.unit:
                self.by_unit.setdefault(self.unit, set()).add(name)
        self.generic_visit(node)


def _node(fn: ast.FunctionDef | ast.AsyncFunctionDef, name: str, path: str) -> Node:
    sig = f"{'async ' if isinstance(fn, ast.AsyncFunctionDef) else ''}def {fn.name}({ast.unparse(fn.args)})"
    if fn.returns:
        sig += f" -> {ast.unparse(fn.returns)}"
    doc = ast.get_docstring(fn) or ""
    n = sum(isinstance(x, ast.stmt) for x in ast.walk(fn)) - 1 - bool(doc)
    return Node(name, path, fn.lineno, fn.end_lineno or fn.lineno, sig, doc[:300], n)


def _register(graph: Graph, tree: ast.Module, module: str, is_pkg: bool, path: str) -> _Resolver:
    r = _Resolver(graph, module, is_pkg, tree)
    graph.defs[module] = set(r.local)
    graph.imports[module] = r.imports

    def walk(body: list[ast.stmt], prefix: str, cls: str | None) -> None:
        for s in body:
            if isinstance(s, _FUNCS):
                q = f"{prefix}.{s.name}"
                graph.nodes[q] = _node(s, q, path)
                graph.edges.setdefault(q, set())
                if cls:
                    graph.classes[cls][1].add(s.name)
            elif isinstance(s, ast.ClassDef):
                q = f"{prefix}.{s.name}"
                bases = [b for e in s.bases if (b := r.call(e, None, None, set()))]
                graph.classes[q] = (bases, set())
                walk(s.body, q, q)

    walk(tree.body, module, None)
    return r


def _edges(graph: Graph, tree: ast.Module, r: _Resolver) -> None:
    scan = _Scan(r)
    scan.visit(tree)
    for q, calls in scan.by_unit.items():
        if q in graph.nodes:
            graph.edges[q].update(calls - {q})


def add_module(graph: Graph, source: str, module: str, path: str, is_pkg: bool = False) -> None:
    tree = ast.parse(source)
    r = _register(graph, tree, module, is_pkg, path)
    _edges(graph, tree, r)


def build_graph(root: Path, package: str) -> Graph:
    graph = Graph()
    parsed = []
    for f in sorted((root / package).rglob("*.py")):
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"))
        except (SyntaxError, ValueError, UnicodeDecodeError, OSError):
            continue
        rel = f.relative_to(root)
        module, is_pkg = _module_name(rel)
        parsed.append((tree, _register(graph, tree, module, is_pkg, rel.as_posix())))
    for tree, r in parsed:
        try:
            _edges(graph, tree, r)
        except RecursionError:  # generated tables (e.g. sympy resolvent_lookup) nest too deep; keep defs, drop edges
            continue
    return graph


def calls_in(source: str, module: str, is_pkg: bool = False, graph: Graph | None = None) -> set[str]:
    tree = ast.parse(source)
    g = Graph(classes=dict(graph.classes), defs=dict(graph.defs),
              imports=dict(graph.imports), nodes=dict(graph.nodes)) if graph else Graph()
    r = _register(g, tree, module, is_pkg, "")
    scan = _Scan(r)
    scan.visit(tree)
    return scan.all


_TEST_DIRS = {"tests", "test", "testing"}


def _is_test(path: str) -> bool:
    p = Path(path)
    return (bool(_TEST_DIRS & set(p.parts[:-1])) or p.name == "conftest.py"
            or p.name.startswith("test_") or p.stem.endswith("_test"))


def _reexported(root: Path, package: str) -> set[str]:
    init = root / package / "__init__.py"
    out = {package}
    try:
        tree = ast.parse(init.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, ValueError, UnicodeDecodeError):
        return out
    r = _Resolver(Graph(), package, True, tree)
    for names in r.imports.values():
        for n in names:
            out.add(n)
            out.add(n.rpartition(".")[0])
    out.update(r.stars)
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "__all__" for t in n.targets):
            out.update(f"{package}.{e.value}" for e in ast.walk(n.value)
                       if isinstance(e, ast.Constant) and isinstance(e.value, str))
    return out


def candidates(graph: Graph, root: Path, package: str) -> list[str]:
    reexp = _reexported(root, package)
    out = []
    for name, n in graph.nodes.items():
        if name in graph.hidden:
            continue
        last = name.rpartition(".")[2]
        if _is_test(n.path) or (last.startswith("__") and last.endswith("__")) or n.n_stmts < 5:
            continue
        module = _module_name(Path(n.path))[0]
        if any(s.startswith("_") and not s.startswith("__") for s in [*Path(n.path).with_suffix("").parts, last]) or module not in reexp:
            out.append(name)
    return sorted(out)


def neighbors(graph: Graph, name: str) -> list[str]:
    me = graph.nodes[name]
    callers = sorted(c for c, cs in graph.edges.items() if name in cs and c in graph.nodes)
    callees = sorted(c for c in graph.edges.get(name, ()) if c in graph.nodes)
    siblings = [n.name for n in sorted(graph.nodes.values(), key=lambda n: n.start) if n.path == me.path]
    return list(dict.fromkeys(x for x in [*callers, *callees, *siblings]
                              if x != name and x not in graph.hidden))[:MENU_SIZE]
