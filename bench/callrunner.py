"""Run one call in a module's namespace and print its repr (capped). Executed inside the container.

Usage: python callrunner.py <module> <call>. Exits nonzero if the call raises.
The reference's top-level imports (verify.prelude) are read from PRELUDE next to this file.
"""
import contextlib
import importlib
import io
import sys
from pathlib import Path

CAP = 10_000  # keep in sync with verify.REPR_CAP
PRELUDE = ".bench_prelude.txt"  # keep in sync with verify.PRELUDE

module, call = sys.argv[1], sys.argv[2]
prelude = Path(__file__).with_name(PRELUDE)
with contextlib.redirect_stdout(io.StringIO()):  # import-time and call prints must not pollute the result
    # same evaluation as verify.test_file: the reference's imports, then the module's namespace on top
    mod = importlib.import_module(module)
    ns = {"__name__": "__bench_prelude__", "__package__": mod.__package__}
    for line in (prelude.read_text() if prelude.exists() else "").splitlines():
        try:
            exec(line, ns)
        except Exception:  # a failing import only fails the calls that need its name
            pass
    out = repr(eval(call, {**ns, **vars(mod)}))
sys.stdout.write(out[:CAP])
