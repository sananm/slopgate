#!/bin/bash
# usage: mkenv.sh <repo> <dist> <extras, e.g. [dev], or empty> [more pip install args...]
# Venv with the repo's own dev requirements (the repo itself is removed again: runs install their own /work),
# plus the prepared tree at /opt/repos/<repo>, built with bench.prepare and import-checked.
set -euxo pipefail
repo=$1 dist=$2 extras=$3; shift 3
cd /build
read -r url sha pkg < <(python -c "from bench.prepare import load_repos; r = load_repos()['$repo']; print(r.url, r.sha, r.package)")
git clone -q "$url" /tmp/src
git -C /tmp/src checkout -q "$sha"
python -m venv /opt/venvs/$repo
/opt/venvs/$repo/bin/pip install --no-cache-dir -q "pip>=25.1"
/opt/venvs/$repo/bin/pip install --no-cache-dir -q -e "/tmp/src$extras" "$@"   # editable: also generates gitignored version files in-tree
/opt/venvs/$repo/bin/pip uninstall -y -q "$dist"
/opt/venvs/$repo/bin/pip freeze > /opt/venvs/$repo.freeze.txt
python - "$repo" "$pkg" <<'PY'
import subprocess, sys
from pathlib import Path
from bench.prepare import prepare
repo, pkg = sys.argv[1:]
check = lambda tree: subprocess.run([f"/opt/venvs/{repo}/bin/python", "-c", f"import {pkg}"], cwd=tree).returncode == 0
prepare(Path("/tmp/src"), Path(f"/opt/repos/{repo}"), check)
PY
rm -rf /tmp/src
