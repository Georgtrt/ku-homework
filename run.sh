#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
export PYTHONIOENCODING=utf-8
PYTHON=${PYTHON:-python3}
"$PYTHON" -m unittest discover -s tests -v
for name in web climate library; do
    printf '\n=== %s ===\n' "$name"
    "$PYTHON" -m src.main --input "examples/$name.cfg"
done
