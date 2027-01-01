#!/bin/sh
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT HUP INT TERM
gcc -std=c99 -Wall -Wextra -Werror -pedantic sensor_core.c sensor_tests.c -o "$tmp/tests"
"$tmp/tests"
gcc -std=c99 -Wall -Wextra -Werror -pedantic sensor_core.c sensor_logger.c -o "$tmp/logger"
"$tmp/logger" demo-input.csv > "$tmp/output.csv"
cmp "$tmp/output.csv" demo-output.csv
python3 report.py "$tmp/output.csv" "$tmp/report.html"
cmp "$tmp/report.html" demo-report.html
python3 -m unittest test_integration -v
