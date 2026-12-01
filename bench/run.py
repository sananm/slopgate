"""Agent harness (spec §6-§7): every chain under setups A, B, C, one fresh `claude -p` session per turn in a container.

CLI: python -m bench.run --chains <dir> --setups A,B,C [--pilot]
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Callable

from bench.build import NO_INSTALL, START_S, _base_tree
from bench.chain import Chain, Turn, load_chain
from bench.config import AGENT_MODEL, AGENT_WALL_CLOCK_S, DATA, HIDDEN_TEST_TIMEOUT_S, PROMPT_VERSION
from bench.env import require_token, run_in_container, slopgate_sha
from bench.llm import _FLAGS
from bench.prepare import load_repos
from bench.verify import test_file

SETUPS = ("A", "B", "C")
WORKDIR = "/work"  # the workspace's path inside the container
PAUSE_S = 30 * 60  # usage-limit wait before retrying the same turn
_PROMPTS = Path(__file__).parent / "prompts"
# Written by `slopgate install` (src/slopgate/cli.py `install`, HOOKS) on a repo without settings; bench never imports
# slopgate, tests/test_bench_run.py checks this matches.
SLOPGATE_SETTINGS = json.dumps({"hooks": {
    "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "slopgate start"}]}],
    "Stop": [{"hooks": [{"type": "command", "command": "slopgate check"}]}]}}, indent=2) + "\n"
# Written by the container entrypoint's `pip install -e /work`, not by the agent: kept out of diff.patch and the
# modified-files count. fnmatch and git pathspec (non-glob magic) both let `*` cross `/`.
ARTIFACTS = ("*.egg-info/*", "*__pycache__/*", "*.pyc", "build/*", ".eggs/*")
_LIMIT = re.compile(r"(usage|rate)[ _-]?limit|hit your limit|limit reached", re.I)
_AUTH = re.compile(r"not logged in|/login|invalid api key|authentication|unauthori[sz]ed|oauth token|\b401\b", re.I)
_GIT_ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}  # no host hooks/ignores/signing

_COMMIT = ("-c", "user.name=bench", "-c", "user.email=bench@localhost", "commit", "-q", "--allow-empty", "--no-verify")

Launch = Callable[..., subprocess.CompletedProcess]  # bench.env.run_in_container's signature


def interface_note(earlier: list[Turn]) -> str:
    """Appendix B.2 interface note, from the requirement specs of earlier turns (never the agent's code)."""
    if not earlier:
        return ""
    rounds = []
    for t in earlier:
        rounds.append(f"### Round {t.index} – `{t.module}`")
        for f in t.functions:
            rounds.append(f"- `{f.name}`\n - Signature: `{f.signature}`\n - Returns: {f.returns}\n"
                          f" - Behaviour: {f.behavior}")
    return (_PROMPTS / "interface_note.txt").read_text(encoding="utf-8").format(rounds="\n".join(rounds))


def render_prompt(chain: Chain, k: int, setup: str) -> str:
    turn = chain.turns[k - 1]
    prompt = (_PROMPTS / "delivery.txt").read_text(encoding="utf-8").format(
        workdir=WORKDIR, requirement=turn.requirement, submit_to=turn.path, module=turn.module)
    note = interface_note(chain.turns[:k - 1]) if setup == "B" else ""
    return prompt + ("\n" + note if note else "")


def base_tree(repo: str) -> Path:
    return _base_tree(load_repos()[repo])


def setup_workspace(chain: Chain, setup: str, work: Path) -> None:
    shutil.copytree(base_tree(chain.repo), work, symlinks=True)
    if setup == "C":
        shutil.copytree(DATA / "cache" / chain.repo, work / ".git" / "slopgate", dirs_exist_ok=True)
        (work / ".claude").mkdir()
        (work / ".claude" / "settings.json").write_text(SLOPGATE_SETTINGS, encoding="utf-8")
        _git(work, "add", "--", ".claude/settings.json")
        _git(work, *_COMMIT, "-m", "add hooks")  # harness-written: keep it out of the turns' diffs


def _write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _write_json(path: Path, data) -> None:
    _write(path, json.dumps(data, indent=2) + "\n")


def _snapshot(work: Path, tar: Path) -> None:
    """The whole workdir, `.git` and untracked generated files included, so a restore is exact."""
    tmp = tar.with_name(tar.name + ".tmp")
    with tarfile.open(tmp, "w") as t:
        t.add(work, arcname=".")
    os.replace(tmp, tar)


def _restore(work: Path, tar: Path) -> None:
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    with tarfile.open(tar) as t:
        t.extractall(work, filter="tar")


def _git(work: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(work), *args], check=True, capture_output=True, text=True,
                          env=_GIT_ENV).stdout


def _commit(work: Path, k: int) -> tuple[str, dict]:
    """Stage and commit the turn. (diff.patch text, changed-path record); build artifacts are excluded and listed."""
    status = _git(work, "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames").split("\0")
    excluded = sorted(p[3:] for p in status if p and any(fnmatch.fnmatch(p[3:], a) for a in ARTIFACTS))
    _git(work, "add", "-A", "--", ".", *(f":(exclude){a}" for a in ARTIFACTS))
    changes = [line.split("\t", 1) for line in _git(work, "diff", "--cached", "--name-status", "--no-renames",
                                                    "HEAD").splitlines()]
    patch = _git(work, "diff", "--cached", "--binary", "--no-renames", "HEAD")
    _git(work, *_COMMIT, "-m", f"turn {k}")
    return patch, {"modified_existing": sorted(p for s, p in changes if s != "A"),
                   "new_files": sorted(p for s, p in changes if s == "A"), "excluded_paths": excluded}


def _events(stdout: str) -> list[dict]:
    out = []
    for line in stdout.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def _final(transcript: list[dict]) -> dict | None:
    return next((e for e in reversed(transcript) if e.get("type") == "result"), None)


def is_usage_limit(result: dict, transcript: list[dict]) -> bool:
    final = _final(transcript)
    if final is None:  # the session died before its result event: only stderr can say why
        return result["exit_code"] != 0 and bool(_LIMIT.search(result.get("stderr_tail", "")))
    return bool(final.get("is_error")) and bool(_LIMIT.search(json.dumps([final.get("result"), final.get("errors")])))


def is_broken_session(result: dict, transcript: list[dict], submitted: bool) -> bool:
    """An auth/login failure, or an error result with no tool use and no submission: a harness problem, not a turn
    the agent failed, so it must halt the run instead of being scored as a missing submission."""
    final = _final(transcript)
    if final is None:
        return result["exit_code"] != 0 and bool(_AUTH.search(result.get("stderr_tail", "")))
    if not final.get("is_error"):
        return False
    contents = [(e.get("message") or {}).get("content") for e in transcript if e.get("type") == "assistant"]
    used_tools = any(isinstance(c, dict) and c.get("type") == "tool_use"
                     for content in contents if isinstance(content, list) for c in content)
    return bool(_AUTH.search(json.dumps([final.get("result"), final.get("errors")]))) or not (used_tools or submitted)


def tool_versions(launch: Launch, repo: str) -> dict:
    """`claude --version` and `agy --version` from the image; one query per harness run."""
    out = {}
    with tempfile.TemporaryDirectory() as w, tempfile.TemporaryDirectory() as o:
        for tool in ("claude", "agy"):
            r = launch(repo, Path(w), Path(o), [tool, "--version"], timeout=START_S + 60, with_agy=tool == "agy")
            out[f"{tool}_version"] = (r.stdout or "").strip() if r.returncode == 0 else None
    return out


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


_FEEDBACK = "Stop hook feedback:\n"  # Claude Code's prefix on a Stop hook's block reason (a synthetic user message)
_SUMMARY = "Stop says: slopgate: "  # Claude Code's prefix on the hook's systemMessage


def _drafts(transcript: list[dict]) -> dict[str, dict[str, str]]:
    """Per Stop-hook feedback event (index as str), each file's text as the agent's Write/Edit results left it.
    shortcut: a file changed by Bash after its last Write/Edit shows its stale text (an Edit result carries the file as
    read before the edit, so the next Edit corrects it); good enough unless agents edit with sed."""
    files, out = {}, {}
    for i, e in enumerate(transcript):
        r = e.get("tool_use_result")
        if e.get("type") == "user" and isinstance(r, dict) and isinstance(r.get("filePath"), str):
            path = r["filePath"].removeprefix(WORKDIR + "/")
            if r.get("type") in ("create", "update") and isinstance(r.get("content"), str):
                files[path] = r["content"]
            elif all(isinstance(r.get(k), str) for k in ("originalFile", "oldString", "newString")):
                files[path] = r["originalFile"].replace(r["oldString"], r["newString"], -1 if r.get("replaceAll") else 1)
        if any(s.startswith(_FEEDBACK) for s in _strings(e.get("message"))) and e.get("type") == "user":
            out[str(i)] = dict(files)
    return out


def slopgate_capture(work: Path, transcript: list[dict]) -> dict:
    """Raw record of what slopgate left: its state files, every transcript string that looks like its hook output
    (Stop-hook block reasons and systemMessages), and the files as written at each block (parse_slopgate_blocks)."""
    state = work / ".git" / "slopgate"
    rounds, stats = state / "rounds.json", state / "stats.jsonl"
    hits = [{"event": i, "type": e.get("type"), "subtype": e.get("subtype"), "text": s}
            for i, e in enumerate(transcript) for s in _strings(e) if "slopgate" in s or "Stop hook" in s]
    return {"rounds": json.loads(rounds.read_text(encoding="utf-8")) if rounds.exists() else None,
            "stats": stats.read_text(encoding="utf-8").splitlines() if stats.exists() else [],
            "hook_outputs": hits, "drafts": _drafts(transcript),
            "unsandboxed": any("running unsandboxed" in h["text"] for h in hits)}


# slopgate's block texts (src/slopgate: clones._clone_text, reinvention.format_finding, semantic.format_question)
_LOC = r"(\S+\.py):\d+ (\S+)"
_ITEMS = (("copy", re.compile(rf"{_LOC} is a copy of\n  {_LOC}\.\n")),
          ("near", re.compile(rf"{_LOC} is (\S+\.py):\d+\n  (\S+) with different constants")),
          ("reinvention", re.compile(rf"{_LOC} reimplements {_LOC}\n")),
          ("question", re.compile(rf"question: {_LOC}\n  looks like {_LOC}(?: \(and \d+ copies of it\))?\.\n")))


def _dotted(path: str, qualname: str) -> str:
    """Canonical definition name, as bench.callgraph names nodes: module of the defining file + qualname."""
    mod = path.removesuffix(".py").replace("/", ".").removesuffix(".__init__")
    return f"{mod}.{qualname}"


def parse_slopgate_blocks(capture: dict) -> list[dict]:
    """Per block item: round, check kind, new and existing function (dotted), draft (the new function's file text when
    the block fired, None if unknown), hook duration, unsandboxed (spec §7.3). Each hook run that got past "allowed"
    writes one stats line and one summary, in order; a block's feedback comes just before its summary.
    Raises on an item it cannot read, so a slopgate format change is never silently scored as no block."""
    stats = [json.loads(line) for line in capture.get("stats", []) if line.strip()]
    runs = iter(stats)
    blocks, pending = [], None
    for h in sorted(capture.get("hook_outputs", []), key=lambda h: h["event"]):
        text = h["text"]
        if h["type"] == "user" and text.startswith(_FEEDBACK):
            pending = h
        elif h["type"] == "system" and text.startswith(_SUMMARY) and not text.startswith(_SUMMARY + "allowed"):
            stat = next(runs, {})
            if pending is None:
                continue
            files = capture.get("drafts", {}).get(str(pending["event"]), {})
            for item in pending["text"][len(_FEEDBACK):].split("\n\n"):
                if item.startswith("note: "):
                    continue
                kind, m = next(((k, m) for k, rx in _ITEMS if (m := rx.match(item + "\n"))), (None, None))
                if m is None:
                    raise ValueError(f"unreadable slopgate block item: {item!r}")
                new_path, new_q, old_path, old_q = m.groups()
                blocks.append({"round": stat.get("round"), "check": kind, "new": _dotted(new_path, new_q),
                               "existing": _dotted(old_path, old_q), "draft": files.get(new_path),
                               "duration_s": stat.get("seconds"), "unsandboxed": "running unsandboxed" in text})
            pending = None
    if pending is not None:  # feedback without its summary: the format changed
        raise ValueError(f"slopgate block without a summary: {pending['text']!r}")
    return blocks


def _run_tests(chain: Chain, turn: Turn, work: Path, launch: Launch) -> dict:
    """Hidden tests from a temp dir against a throwaway copy of the workspace, so they cannot touch the next turn."""
    names = [f"test_call_{i}" for i in range(len(turn.calls))]
    if not (work / turn.path).is_file():  # a turn without the file fails all of its tests
        return {"returncode": None, "calls": [{"name": n, "status": "fail"} for n in names]}
    with tempfile.TemporaryDirectory() as tmp:
        copy, out = Path(tmp) / "work", Path(tmp) / "out"
        shutil.copytree(work, copy, symlinks=True)
        out.mkdir()
        test = f"turn{turn.index}_test.py"
        (out / test).write_text(test_file(turn.module, turn.calls, turn.reference), encoding="utf-8")
        r = launch(chain.repo, copy, out,
                   ["timeout", str(HIDDEN_TEST_TIMEOUT_S), "python", "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    "--junitxml=/out/junit.xml", f"/out/{test}"], timeout=HIDDEN_TEST_TIMEOUT_S + START_S, env=NO_INSTALL)
        junit = out / "junit.xml"
        cases = {c.get("name"): c for c in ET.parse(junit).iter("testcase")} if junit.exists() else {}
    calls = []
    for n in names:
        c = cases.get(n)
        fail = None if c is None else c.find("failure")
        if c is None or c.find("error") is not None or c.find("skipped") is not None:
            status = "error"  # not run (collection error, timeout), or a setup error
        elif fail is None:
            status = "pass"
        else:  # a wrong value fails the test's own assert; anything the call raised is an error
            status = "fail" if fail.get("message", "").startswith("assert ") else "error"
        calls.append({"name": n, "status": status})
    return {"returncode": r.returncode, "calls": calls}


def run_turn(chain: Chain, k: int, setup: str, work: Path, out: Path, launch: Launch, tools: dict | None = None) -> dict:
    """One turn. Restores `work` from `pre_turn<k>.tar` if it exists, else takes it. On a usage limit returns the
    result with `usage_limit` set and writes no records; on a broken session (is_broken_session) raises and writes
    none; otherwise writes them all, `done.json` last."""
    turn = chain.turns[k - 1]
    tar = out.parent / f"pre_turn{k}.tar"
    if tar.exists():
        _restore(work, tar)
    else:
        _snapshot(work, tar)
    shutil.rmtree(out, ignore_errors=True)
    tools = tools if tools is not None else tool_versions(launch, chain.repo)
    cmd = ["timeout", str(AGENT_WALL_CLOCK_S), "claude", "-p", render_prompt(chain, k, setup), "--model", AGENT_MODEL,
           "--output-format", "stream-json", "--verbose", "--permission-mode", "bypassPermissions", *_FLAGS]
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory() as scratch:
        # IS_SANDBOX: Claude Code refuses bypassPermissions as root unless told it is sandboxed (the container is)
        r = launch(chain.repo, work, Path(scratch), cmd, timeout=AGENT_WALL_CLOCK_S + START_S,
                   env={"IS_SANDBOX": "1"}, with_token=True, with_agy=setup == "C")
    wall = time.monotonic() - t0
    stdout = r.stdout or ""
    transcript = _events(stdout)
    final = _final(transcript) or {}
    result = {"exit_code": r.returncode, "wall_time_s": round(wall, 3),
              "timed_out": r.returncode in (-9, 124), "is_error": final.get("is_error"),
              "subtype": final.get("subtype"), "num_turns": final.get("num_turns"), "usage": final.get("usage"),
              "total_cost_usd": final.get("total_cost_usd"), "stderr_tail": (r.stderr or "")[-2000:],
              "versions": {"slopgate_sha": slopgate_sha(), **tools, "agent_model": AGENT_MODEL,
                           "author_model": chain.author_model, "repo_sha": chain.sha,
                           "prompt_version": PROMPT_VERSION, "chain_prompt_version": chain.prompt_version}}
    if is_usage_limit(result, transcript):
        return {**result, "usage_limit": True}
    if is_broken_session(result, transcript, (work / turn.path).is_file()):
        raise RuntimeError(f"agent session failed without working (auth?), turn {k} of {chain.chain_id}/{setup}: "
                           f"{final.get('result')!r} {result['stderr_tail'][-500:]}")
    out.mkdir(parents=True)
    _write(out / "transcript.jsonl", stdout)
    submission = work / turn.path
    if submission.is_file():
        shutil.copyfile(submission, out / "submission.py.tmp")
        os.replace(out / "submission.py.tmp", out / "submission.py")
    patch, changes = _commit(work, k)
    _write(out / "diff.patch", patch)
    result.update(changes)
    _write_json(out / "result.json", result)
    tests = _run_tests(chain, turn, work, launch)
    _write_json(out / "tests.json", tests)
    if setup == "C":
        _write_json(out / "slopgate.json", slopgate_capture(work, transcript))
    _write_json(out / "done.json", {"passed": sum(c["status"] == "pass" for c in tests["calls"]),
                                    "total": len(tests["calls"])})
    tar.unlink()  # the turn's commit keeps its tracked state; full tars of every turn would fill the disk
    return result


def run_chain(chain: Chain, setup: str, root: Path, launch: Launch, tools: dict | None = None,
              sleep: Callable[[float], None] = time.sleep, log: Callable[[dict], None] = lambda e: None) -> None:
    """Turns 1-5 of one chain under one setup. Done turns are skipped; an unfinished turn is rerun from its snapshot."""
    base = root / setup / chain.chain_id
    work = base / "work"
    for turn in chain.turns:
        k = turn.index
        out = base / f"turn{k}"
        if (out / "done.json").exists():
            continue
        if k == 1 and not (base / "pre_turn1.tar").exists():  # also redoes a workspace a crash left half-copied
            shutil.rmtree(work, ignore_errors=True)
            base.mkdir(parents=True, exist_ok=True)
            setup_workspace(chain, setup, work)
        while run_turn(chain, k, setup, work, out, launch, tools).get("usage_limit"):
            log({"event": "usage_limit_pause", "chain": chain.chain_id, "setup": setup, "turn": k,
                 "time": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "sleep_s": PAUSE_S})
            sleep(PAUSE_S)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="python -m bench.run")
    ap.add_argument("--chains", type=Path, required=True, help="directory searched for */chain.json")
    ap.add_argument("--setups", default=",".join(SETUPS))
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args(argv)
    require_token()
    setups = args.setups.split(",")
    if not set(setups) <= set(SETUPS):
        ap.error(f"setups must be among {SETUPS}")
    chains = [load_chain(p.parent) for p in sorted(args.chains.rglob("chain.json"))]
    if not chains:
        ap.error(f"no chain.json under {args.chains}")
    root = DATA / "runs" / ("pilot" if args.pilot else "")
    root.mkdir(parents=True, exist_ok=True)

    def log(entry: dict) -> None:
        print(json.dumps(entry), flush=True)
        with (root / "harness_log.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    tools = tool_versions(run_in_container, chains[0].repo)
    log({"event": "start", "chains": [c.chain_id for c in chains], "setups": setups, **tools})
    for chain in chains:  # A, B, C for chain 1, then chain 2, ... (spec §10 step 7)
        for setup in setups:
            run_chain(chain, setup, root, run_in_container, tools, log=log)
            log({"event": "chain_setup_done", "chain": chain.chain_id, "setup": setup})


if __name__ == "__main__":
    main()
