"""Prepare a repo copy: strip tests and git history before an agent starts."""
import os
import shutil
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

_DIRS = {"tests", ".pytest_cache", ".hypothesis"}


@dataclass(frozen=True)
class Repo:
    name: str
    url: str
    tag: str
    sha: str
    package: str
    python: str


def load_repos() -> dict[str, Repo]:
    data = tomllib.loads((Path(__file__).parent / "repos.toml").read_text())
    return {k: Repo(name=k, **v) for k, v in data.items() if isinstance(v, dict)}


def strip_tests(tree: Path) -> list[Path]:
    removed = []
    for p in sorted(tree.rglob("*")):
        if not p.exists():  # inside an already-removed directory
            continue
        if p.is_dir() and p.name in _DIRS:
            shutil.rmtree(p)
        elif p.is_file() and (
            p.name == "conftest.py"
            or (p.suffix == ".py" and (p.name.startswith("test_") or p.stem.endswith("_test")))
        ):
            p.unlink()
        else:
            continue
        removed.append(p)
    return sorted(removed)


def fresh_repo(tree: Path) -> None:
    shutil.rmtree(tree / ".git", ignore_errors=True)
    env = {"GIT_AUTHOR_NAME": "bench", "GIT_AUTHOR_EMAIL": "bench@local",
           "GIT_COMMITTER_NAME": "bench", "GIT_COMMITTER_EMAIL": "bench@local"}
    env = {**os.environ, **env}
    for cmd in (["init", "-b", "main"], ["add", "-A"], ["commit", "-m", "prepared"]):
        subprocess.run(["git", "-C", str(tree), *cmd], check=True, env=env, capture_output=True)


def prepare(src: Path, dst: Path, import_check: Callable[[Path], bool]) -> list[Path]:
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git"))
    removed = strip_tests(dst)
    fresh_repo(dst)
    if not import_check(dst):
        raise RuntimeError("package no longer imports")
    return removed
