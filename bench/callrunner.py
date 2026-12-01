"""Run one call in a module's namespace and print its repr (capped). Executed inside the container.

Usage: python callrunner.py <module> <call>. Exits nonzero if the call raises.
"""
import contextlib
import importlib
import io
import sys

CAP = 10_000  # keep in sync with verify.REPR_CAP

module, call = sys.argv[1], sys.argv[2]
with contextlib.redirect_stdout(io.StringIO()):  # import-time and call prints must not pollute the result
    out = repr(eval(call, dict(vars(importlib.import_module(module)))))
sys.stdout.write(out[:CAP])
