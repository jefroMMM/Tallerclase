#!/bin/sh
set -eu

until wget -qO- http://inventory:5000/health >/dev/null 2>&1; do
  echo "Waiting for inventory..."
  sleep 2
done

zap-baseline.py -t http://inventory:5000 -r zap_report.html -J zap_report.json -I -m 5 -w zap_warnings.md -d
