#!/bin/sh
# Repeats the results for seams of up to 6 columns in about 2 minutes. Needs python3, numpy and python-sat.
set -e
cd "$(dirname "$0")"
python3 end.py 1 2 3 4 5 6
python3 test.py
python3 forced.py
