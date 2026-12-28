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
# Claude Code's usage-limit texts (from the 2.1.325 binary: "You've hit your session limit", "5-hour limit reached",
# "Usage limit reached", ...); never "Context limit reached"
LIMIT = re.compile(r"(usage|session|weekly|rate|hour)[ _-]?limit|hit your\b[^.\n]{0,40}?\b(limit|budget)", re.I)
LIMIT_PAUSE_S = 30 * 60  # wait before retrying a call that hit the usage limit
_FLAGS = ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
          "--no-session-persistence"]


def is_limit(result: dict) -> bool:
    """A `claude -p` result event (json output, or stream-json's last event) that failed on a usage limit."""
    return bool(result.get("is_error")) and (
        result.get("api_error_status") == 429 or bool(LIMIT.search(json.dumps([result.get("result"), result.get("errors")]))))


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
             **{k: out.get(k) for k in ("is_error", "duration_ms", "num_turns", "total_cost_usd", "usage")},
             **({"error": str(out.get("result"))[:500], "api_error_status": out.get("api_error_status")}
                if out.get("is_error") else {})})
        if not is_limit(out):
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
