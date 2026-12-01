import subprocess
from pathlib import Path

from bench import env


def _mounts(args):
    return [args[i + 1] for i, a in enumerate(args) if a == "-v"]


def test_docker_args_mounts_only_work_and_out(tmp_path, monkeypatch):
    agy = tmp_path / "agy-config"
    agy.mkdir()
    monkeypatch.setattr(env, "AGY_CONFIG", agy)
    work, out = tmp_path / "w", tmp_path / "o"
    args = env.docker_args("seaborn", work, out, {"A": "1"}, ["true"])
    assert _mounts(args) == [
        f"{work}:/work", f"{out}:/out", f"{agy}:{env.AGY_CONTAINER_CONFIG}:ro"]
    assert "VIRTUAL_ENV=/opt/venvs/seaborn" in args
    assert args[args.index("-w") + 1] == "/work"
    assert any(a.startswith("slopgate-bench:") for a in args)
    home = str(Path.home())
    assert [a for a in args if home in a and str(agy) not in a and str(tmp_path) not in a] == []


def test_timeout_returns_minus_nine(tmp_path):
    calls = []

    def runner(args, **kw):
        calls.append(args)
        if args[:2] == ["docker", "run"]:
            raise subprocess.TimeoutExpired(args, 1, output=b"partial")
        return subprocess.CompletedProcess(args, 0)

    r = env.run_in_container("seaborn", tmp_path, tmp_path, ["sleep", "9"], timeout=1, runner=runner)
    name = calls[0][calls[0].index("--name") + 1]
    assert r.returncode == -9
    assert calls[-1] == ["docker", "kill", name]


def test_input_is_passed_with_dash_i(tmp_path):
    seen = []

    def runner(args, **kw):
        seen.append((args, kw))
        return subprocess.CompletedProcess(args, 0)

    env.run_in_container("seaborn", tmp_path, tmp_path, ["cat"], timeout=1, input="hi", runner=runner)
    env.run_in_container("seaborn", tmp_path, tmp_path, ["cat"], timeout=1, runner=runner)
    assert "-i" in seen[0][0] and seen[0][1]["input"] == "hi"
    assert "-i" not in seen[1][0] and "input" not in seen[1][1]
