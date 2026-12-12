#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ] || [ ! -r app/streamlit_app.py ]; then
 echo 'Prepare the local Python environment and app as described in README.md.' >&2
 exit 1
fi
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
exec .venv/bin/python -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --browser.gatherUsageStats false "$@"
