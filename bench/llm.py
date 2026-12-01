"""Author-model calls: `claude -p` inside the container, structured JSON out."""
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Callable

from bench.config import AUTHOR_MODEL
from bench.env import run_in_container

AUTHOR_CALL_TIMEOUT_S = 900
_REPO = "seaborn"  # authoring needs no repo; this only picks the image's venv
_FLAGS = ["--setting-sources", "project", "--strict-mcp-config", "--disable-slash-commands",
          "--no-session-persistence"]


def _in_container(cmd: list[str], prompt: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as out:
        return run_in_container(_REPO, Path(work), Path(out), cmd, timeout=AUTHOR_CALL_TIMEOUT_S, input=prompt,
                                with_token=True)


def ask_json(prompt: str, schema: dict, *, model: str = AUTHOR_MODEL,
             call: Callable[[list[str], str], subprocess.CompletedProcess] | None = None) -> dict | None:
    """The schema-validated object, or None on any failure. `call(cmd, stdin_text)` replaces the container run (tests).
    The prompt goes on stdin: one argv string is capped at 128 KiB in the container."""
    cmd = ["claude", "-p", "--model", model, "--output-format", "json",
           "--json-schema", json.dumps(schema), *_FLAGS]
    r = (call or _in_container)(cmd, prompt)
    try:
        if r.returncode or not r.stdout:
            return None
        out = json.loads(r.stdout)
        if out.get("is_error"):
            return None
        obj = out.get("structured_output")
        if obj is None:
            obj = json.loads(out["result"])
        return obj if isinstance(obj, dict) else None
    except (ValueError, KeyError, TypeError, AttributeError):
        return None
