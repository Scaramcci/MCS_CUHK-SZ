#!/usr/bin/env bash
set -u
unset PYTHONPATH
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 MPLBACKEND=Agg
mkdir -p replay
run() {
    local name="$1"
    shift
    date -u +'%FT%TZ' >"replay/$name.start.txt"
    printf '%q ' "$@" >"replay/$name.command.txt"
    "$@" >"replay/$name.stdout.txt" 2>"replay/$name.stderr.txt"
    local code=$?
    printf '%s\n' "$code" >"replay/$name.exit.txt"
    date -u +'%FT%TZ' >"replay/$name.end.txt"
    return "$code"
}
case "$1" in
 p2)
    run p2 .venv/bin/python src/p2/p2.py --output-dir replay/p2 ;;
 p3)
    run environment .venv/bin/python -c 'import platform; print(platform.platform()); print(platform.python_version())'
    run freeze .bootstrap/bin/uv pip freeze --python .venv/bin/python
    sha256sum src/p?/p?.py >replay/source.sha256
    run tests .venv/bin/python -m unittest discover -s tests -v
    run split .venv/bin/python mnist.py &&
      run p3 .venv/bin/python src/p3/p3.py --output-dir replay/p3 ;;
esac
