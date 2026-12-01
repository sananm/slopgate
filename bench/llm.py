"""Author-model calls: `claude -p` inside the container, structured JSON out."""
import json
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Callable

from bench.config import AUTHOR_MODEL
from bench.env import run_in_container

AUTHOR_CALL_TIMEOUT_S = 900
_REPO = "seaborn"  # authoring needs no repo; this only picks the image's venv
LIMIT = re.compile(r"(usage|rate)[ _-]?limit|hit your limit|limit reached", re.I)  # Claude Code's usage-limit texts
LIMIT_PAUSE_S = 30 * 60  # wait before retrying a call that hit the usage limit
_FLAGS = ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
          "--no-session-persistence"]


def _in_container(cmd: list[str], prompt: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as out:
        return run_in_container(_REPO, Path(work), Path(out), cmd, timeout=AUTHOR_CALL_TIMEOUT_S, input=prompt,
                                with_token=True)


def ask_json(prompt: str, schema: dict, *, model: str = AUTHOR_MODEL,
             call: Callable[[list[str], str], subprocess.CompletedProcess] | None = None,
             log: Callable[[dict], None] = lambda e: None,
             sleep: Callable[[float], None] = time.sleep) -> dict | None:
    """The schema-validated object, or None on any failure. `call(cmd, stdin_text)` replaces the container run (tests).
    The prompt goes on stdin: one argv string is capped at 128 KiB in the container. Each call's usage and cost go
    to `log`; a usage-limit failure waits and retries, so a limit never counts as a failed authoring attempt."""
    cmd = ["claude", "-p", "--model", model, "--output-format", "json",
           "--json-schema", json.dumps(schema), *_FLAGS]
    while True:
        t0 = time.monotonic()
        r = (call or _in_container)(cmd, prompt)
        try:
            out = json.loads(r.stdout) if r.stdout else {}
            out = out if isinstance(out, dict) else {}
        except ValueError:
            out = {}
        log({"event": "llm_call", "model": model, "returncode": r.returncode, "wall_s": round(time.monotonic() - t0, 1),
             **{k: out.get(k) for k in ("is_error", "duration_ms", "num_turns", "total_cost_usd", "usage")}})
        if not (out.get("is_error") and LIMIT.search(json.dumps([out.get("result"), out.get("errors")]))):
            break
        log({"event": "usage_limit_pause", "result": out.get("result"), "sleep_s": LIMIT_PAUSE_S,
             "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
        sleep(LIMIT_PAUSE_S)
    try:
        if r.returncode or not out or out.get("is_error"):
            return None
        obj = out.get("structured_output")
        if obj is None:
            obj = json.loads(out["result"])
        return obj if isinstance(obj, dict) else None
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
