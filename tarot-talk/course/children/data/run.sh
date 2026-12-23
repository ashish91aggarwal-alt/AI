#!/bin/bash
# Rebuilds every number of the course. Needs a python with pyswisseph: PY=/path/to/python ./run.sh
cd "$(dirname "$0")"; PY=${PY:-python3}
$PY ../../kit/charts.py . && $PY ../../kit/score.py . && $PY child.py && $PY child.py count
