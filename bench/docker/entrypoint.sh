#!/bin/sh
export PATH="$VIRTUAL_ENV/bin:$PATH"
# Make `import <pkg>` resolve to the run's own tree. PYTHONPATH always works; the editable install adds
# metadata and scripts, but can fail on trees without tests (sympy's setup.py lists its test packages).
export PYTHONPATH=/work
if [ -f /work/pyproject.toml ] || [ -f /work/setup.py ]; then
    out=$(pip install -e /work --no-deps -q 2>&1) || echo "entrypoint: editable install failed, using PYTHONPATH only: $out" | tail -n 5 >&2
fi
exec "$@"
