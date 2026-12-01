import subprocess
from pathlib import Path

import pytest

from bench.prepare import fresh_repo, load_repos, prepare, strip_tests


def _tree(root: Path) -> None:
    for f in ["pkg/tests/test_a.py", "pkg/conftest.py", "pkg/foo_test.py",
              "pkg/testing/__init__.py", "pkg/core.py"]:
        (root / f).parent.mkdir(parents=True, exist_ok=True)
        (root / f).write_text("x = 1\n")


def _git(tree, *a):
    return subprocess.run(["git", "-C", str(tree), *a], capture_output=True, text=True, check=True).stdout.strip()


def test_strip_tests(tmp_path):
    _tree(tmp_path)
    removed = strip_tests(tmp_path)
    left = sorted(str(p.relative_to(tmp_path)) for p in tmp_path.rglob("*") if p.is_file())
    assert left == ["pkg/core.py", "pkg/testing/__init__.py"]
    assert removed == sorted(removed) and tmp_path / "pkg/conftest.py" in removed


def test_fresh_repo_single_commit(tmp_path):
    _tree(tmp_path)
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    fresh_repo(tmp_path)
    fresh_repo(tmp_path)  # history from the first run must be gone
    assert _git(tmp_path, "rev-list", "--count", "HEAD") == "1"
    assert _git(tmp_path, "log", "-1", "--format=%an <%ae> %s") == "bench <bench@local> prepared"


def test_prepare_raises_when_import_breaks(tmp_path):
    src = tmp_path / "src"
    _tree(src)
    with pytest.raises(RuntimeError, match="package no longer imports"):
        prepare(src, tmp_path / "dst", lambda p: False)


def test_prepare_ok(tmp_path):
    src = tmp_path / "src"
    _tree(src)
    removed = prepare(src, tmp_path / "dst", lambda p: True)
    assert len(removed) == 3 and not (tmp_path / "dst/pkg/conftest.py").exists()


def test_load_repos():
    r = load_repos()
    assert set(r) == {"seaborn", "xarray", "sympy", "sphinx"}
    assert all(len(x.sha) == 40 and x.python == "3.12" for x in r.values())
