import subprocess
from pathlib import Path

from bench import env


def _mounts(args):
    return [args[i + 1] for i, a in enumerate(args) if a == "-v"]


def test_docker_args_mounts_only_work_and_out(tmp_path):
    agy = tmp_path / "agy-config"
    work, out = tmp_path / "w", tmp_path / "o"
    assert _mounts(env.docker_args("seaborn", work, out, {}, ["true"])) == [f"{work}:/work", f"{out}:/out"]
    args = env.docker_args("seaborn", work, out, {"A": "1"}, ["true"], agy=agy)
    assert _mounts(args) == [f"{work}:/work", f"{out}:/out", f"{agy}:{env.AGY_CONTAINER_CONFIG}"]
    assert "VIRTUAL_ENV=/opt/venvs/seaborn" in args
    assert args[args.index("-w") + 1] == "/work"
    assert any(a.startswith("slopgate-bench:") for a in args)
    home = str(Path.home())
    assert [a for a in args if home in a and str(agy) not in a and str(tmp_path) not in a] == []


def test_agy_login_is_mounted_as_a_writable_copy_deleted_after(tmp_path, monkeypatch):
    login = tmp_path / "login"
    login.mkdir()
    (login / "token").write_text("t")
    monkeypatch.setattr(env, "AGY_CONFIG", login)
    seen = []

    def runner(args, **kw):
        src = Path(_mounts(args)[2].split(":")[0])
        (src / "written").write_text("x")  # agy writes into its config dir
        seen.append((src, (src / "token").read_text()))
        return subprocess.CompletedProcess(args, 0)

    env.run_in_container("seaborn", tmp_path, tmp_path, ["agy"], timeout=1, with_agy=True, runner=runner)
    (copy, token), = seen
    assert token == "t" and copy != login and not copy.exists()
    assert sorted(p.name for p in login.iterdir()) == ["token"]  # the login itself is untouched
    env.run_in_container("seaborn", tmp_path, tmp_path, ["true"], timeout=1,
                         runner=lambda args, **kw: seen.append(_mounts(args)) or subprocess.CompletedProcess(args, 0))
    assert len(seen[1]) == 2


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


def _env_names(args):
    return [args[i + 1].split("=")[0] for i, a in enumerate(args) if a == "-e"]


def test_token_only_when_asked(tmp_path, monkeypatch):
    monkeypatch.setenv(env.TOKEN_VAR, "secret")
    seen = []
    runner = lambda args, **kw: seen.append(args) or subprocess.CompletedProcess(args, 0)
    env.run_in_container("seaborn", tmp_path, tmp_path, ["true"], timeout=1, runner=runner)
    env.run_in_container("seaborn", tmp_path, tmp_path, ["true"], timeout=1, with_token=True, runner=runner)
    assert env.TOKEN_VAR not in _env_names(seen[0])
    assert env.TOKEN_VAR in _env_names(seen[1]) and not any("secret" in a for a in seen[1])


def test_image_tag_tracks_build_context(tmp_path, monkeypatch):
    for f in env._CONTEXT:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_bytes((env._BENCH / f).read_bytes())
    monkeypatch.setattr(env, "_BENCH", tmp_path)
    before = env.image()
    assert before.startswith(f"slopgate-bench:{env.slopgate_sha()}-")
    (tmp_path / "docker" / "entrypoint.sh").write_text("#!/bin/sh\nexec \"$@\"\n")
    assert env.image() != before


def test_entrypoint_skips_install_when_asked(tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    (work / "setup.py").write_text("")
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    (bin_ / "pip").write_text(f"#!/bin/sh\necho pip >> {tmp_path}/log\n")
    (bin_ / "pip").chmod(0o755)
    script = (env._BENCH / "docker" / "entrypoint.sh").read_text().replace("/work", str(work))
    (tmp_path / "ep.sh").write_text(script)
    base = {"PATH": f"{bin_}:/usr/bin:/bin", "VIRTUAL_ENV": str(tmp_path / "venv")}
    subprocess.run(["sh", str(tmp_path / "ep.sh"), "true"], env={**base, "BENCH_NO_INSTALL": "1"}, check=True)
    assert not (tmp_path / "log").exists()
    subprocess.run(["sh", str(tmp_path / "ep.sh"), "true"], env=base, check=True)
    assert (tmp_path / "log").read_text() == "pip\n"
