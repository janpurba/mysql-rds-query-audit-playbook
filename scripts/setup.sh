#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

command -v docker >/dev/null || { echo "Docker is required" >&2; exit 1; }
command -v python3 >/dev/null || { echo "Python 3 is required" >&2; exit 1; }

ORDER_COUNT="${LAB_ORDER_COUNT:-50000}"
python3 scripts/generate_data.py --orders "$ORDER_COUNT"
docker compose up -d --wait mysql
docker compose cp data/generated/. mysql:/var/lib/mysql-files/
docker compose exec -T mysql mysql --protocol=TCP -h127.0.0.1 --local-infile=1 -uroot -proot < sql/00_schema.sql
docker compose exec -T mysql mysql --protocol=TCP -h127.0.0.1 --local-infile=1 -uroot -proot < sql/01_load_data.sql

echo "MySQL audit dataset is ready on localhost:3307"
