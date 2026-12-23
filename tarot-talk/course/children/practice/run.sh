#!/bin/bash
# Rebuilds every number of the practice book. PY=/path/to/python ./run.sh   (make_people.py is only for a new set of people)
cd "$(dirname "$0")"; PY=${PY:-python3}
$PY ../../kit/charts.py . && $PY ../../kit/score.py . && $PY ../data/child.py .
