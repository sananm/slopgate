"""Build the benchmark image and run commands in it. The container is the only containment."""
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import uuid
from pathlib import Path
from typing import Callable, Mapping

from bench.config import AGY_CONFIG, AGY_CONTAINER_CONFIG, DATA
from bench.prepare import load_repos

_BENCH = Path(__file__).parent
_ROOT = _BENCH.parent
TOKEN_VAR = "CLAUDE_CODE_OAUTH_TOKEN"


def slopgate_sha() -> str:
    return tomllib.loads((_BENCH / "repos.toml").read_text())["slopgate_sha"]


# Files whose change changes the image (bench/ code other than prepare.py is not used by the image build)
_CONTEXT = ("docker/Dockerfile", "docker/entrypoint.sh", "docker/mkenv.sh", "prepare.py", "repos.toml")


def image() -> str:
    """Tagged by the slopgate commit and the build-context files, so an edit to them never reuses a stale image."""
    h = hashlib.sha256()
    for f in _CONTEXT:
        h.update(f"{f}\0{hashlib.sha256((_BENCH / f).read_bytes()).hexdigest()}\0".encode())
    return f"slopgate-bench:{slopgate_sha()}-{h.hexdigest()[:12]}"


def docker_args(repo: str, workdir: Path, outdir: Path, env: Mapping[str, str | None],
                cmd: list[str], name: str | None = None, interactive: bool = False, agy: Path | None = None) -> list[str]:
    """`docker run` argv. An env value of None is passed by name only, so the secret stays off the command line.
    `agy` is a per-run copy of the agy login to mount (see run_in_container)."""
    load_repos()[repo]  # unknown repo -> KeyError
    mounts = [f"{workdir}:/work", f"{outdir}:/out"] + ([f"{agy}:{AGY_CONTAINER_CONFIG}"] if agy else [])
    args = ["docker", "run", "--rm"] + (["-i"] if interactive else []) + (["--name", name] if name else [])
    for m in mounts:
        args += ["-v", m]
    for k, v in {**env, "VIRTUAL_ENV": f"/opt/venvs/{repo}"}.items():
        args += ["-e", k if v is None else f"{k}={v}"]
    return args + ["-w", "/work", image(), *cmd]


def require_token() -> None:
    """CLI start: without the token every model call fails, and would be scored or logged as the model's failure."""
    if not os.environ.get(TOKEN_VAR):
        sys.exit(f"{TOKEN_VAR} is not set: create one with `claude setup-token` and export it")


def run_in_container(repo: str, workdir: Path, outdir: Path, cmd: list[str], *, timeout: float,
                     env: dict | None = None, input: str | None = None, with_token: bool = False,
                     with_agy: bool = False, runner: Callable = subprocess.run) -> subprocess.CompletedProcess:
    """`with_token` passes the Claude auth token through: only for model calls, never for generated code.
    `with_agy` mounts the agy login: only for setup C agent sessions (slopgate's judge) and version queries. agy
    writes into its config dir (project id, sqlite, logs), so it gets a per-run copy, deleted afterwards."""
    env = dict(env or {})
    if with_token and TOKEN_VAR in os.environ:
        env.setdefault(TOKEN_VAR, None)
    name = f"bench-{uuid.uuid4().hex[:12]}"
    extra = {} if input is None else {"input": input}
    with tempfile.TemporaryDirectory() as tmp:
        agy = None
        if with_agy and AGY_CONFIG.is_dir():  # a missing source would make docker create it on the host
            agy = Path(tmp) / "antigravity-cli"
            shutil.copytree(AGY_CONFIG, agy, symlinks=True)
        args = docker_args(repo, workdir, outdir, env, cmd, name, interactive=input is not None, agy=agy)
        try:
            return runner(args, capture_output=True, text=True, timeout=timeout, **extra)
        except subprocess.TimeoutExpired as e:
            runner(["docker", "kill", name], capture_output=True)  # run's timeout only kills the client
            text = lambda b: b.decode(errors="replace") if isinstance(b, bytes) else b
            return subprocess.CompletedProcess(args, -9, text(e.stdout), text(e.stderr))


def build_image() -> None:
    """Build from a throwaway context: slopgate exported from its recorded commit, never the working tree."""
    with tempfile.TemporaryDirectory() as ctx_dir:
        ctx = Path(ctx_dir)
        (ctx / "slopgate").mkdir()
        archive = subprocess.run(["git", "-C", str(_ROOT), "archive", slopgate_sha()],
                                 check=True, capture_output=True).stdout
        tmp_tar = ctx / "slopgate.tar"
        tmp_tar.write_bytes(archive)
        with tarfile.open(tmp_tar) as t:
            t.extractall(ctx / "slopgate", filter="data")
        tmp_tar.unlink()
        shutil.copytree(_BENCH, ctx / "bench", ignore=shutil.ignore_patterns("data", "docker", "__pycache__"))
        shutil.copytree(_BENCH / "docker", ctx, dirs_exist_ok=True)
        subprocess.run(["docker", "build", "-t", image(), str(ctx)], check=True)


def warm_cache(repo: str, timeout: float = 4 * 3600) -> Path:
    """Run `slopgate install` on a copy of the prepared tree; keep its `.git/slopgate/` for reuse by every run."""
    dest = DATA / "cache" / repo
    with tempfile.TemporaryDirectory() as tmp:
        work, out = Path(tmp, "work"), Path(tmp, "out")
        work.mkdir(), out.mkdir()
        r = run_in_container(repo, work, out,
                             ["sh", "-c", f"cp -a /opt/repos/{repo}/. /work/ && slopgate install /work"],
                             timeout=timeout)
        if r.returncode:
            raise RuntimeError(f"slopgate install failed ({r.returncode}): {r.stderr[-2000:]}")
        shutil.rmtree(dest, ignore_errors=True)
        shutil.copytree(work / ".git" / "slopgate", dest)
    return dest


if __name__ == "__main__":
    if sys.argv[1:] != ["build"]:
        sys.exit("usage: python -m bench.env build")
    build_image()
