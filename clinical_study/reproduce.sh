#!/usr/bin/env bash
# Run from any directory. Downloads ~4.5 GB of public archives plus extracted data.
# External: Python 3.12, GCC/Make, xPack ARM GCC 14.2.1-1.1, pandoc, XeLaTeX.
set -euo pipefail
TASK_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$TASK_ROOT"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MPLCONFIGDIR="${TMPDIR:-/tmp}/knee-mpl-cache"
export XDG_CACHE_HOME="${TMPDIR:-/tmp}/knee-xdg-cache"
PYTHON_BIN="${PYTHON_BIN:-$TASK_ROOT/.venv/bin/python}"
if [[ ! -x "$PYTHON_BIN" ]]; then
  python3 -m venv .venv
fi
"$PYTHON_BIN" -m pip install -r clinical_study/requirements.txt
"$PYTHON_BIN" clinical_study/scripts/acquire.py
"$PYTHON_BIN" clinical_study/scripts/acquire_positive_control.py
"$PYTHON_BIN" clinical_study/scripts/data_io.py
"$PYTHON_BIN" clinical_study/scripts/benchmark.py
"$PYTHON_BIN" clinical_study/scripts/bone_calibration.py
"$PYTHON_BIN" clinical_study/scripts/observability.py
"$PYTHON_BIN" clinical_study/scripts/diagnostics.py
"$PYTHON_BIN" clinical_study/scripts/opensim_audit.py
"$PYTHON_BIN" clinical_study/scripts/physical_pairing.py
"$PYTHON_BIN" clinical_study/scripts/positive_control.py
"$PYTHON_BIN" clinical_study/scripts/embedded_export.py
"$PYTHON_BIN" clinical_study/scripts/tests_numeric.py 2>&1 | tee clinical_study/results/numerical_tests.txt
make test 2>&1 | tee clinical_study/results/existing_firmware_tests.txt
"$PYTHON_BIN" clinical_study/scripts/clinical_metadata.py
"$PYTHON_BIN" clinical_study/scripts/supplement_tables.py
"$PYTHON_BIN" clinical_study/scripts/figures.py
"$PYTHON_BIN" clinical_study/scripts/build_manuscript.py
"$PYTHON_BIN" clinical_study/scripts/report.py
