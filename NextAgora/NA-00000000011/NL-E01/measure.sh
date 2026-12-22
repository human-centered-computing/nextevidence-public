#!/bin/sh
set -eu
docker compose ps
docker compose exec -T api python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:8080/health").read().decode())'
docker stats --no-stream --format '{{.CPUPerc}} {{.MemUsage}}' "$(docker compose ps -q api)"
docker compose exec -T -e NEXTLANGUAGE_TEST_URL=http://127.0.0.1:8080 api python - < benchmark.py
docker stats --no-stream --format '{{.CPUPerc}} {{.MemUsage}}' "$(docker compose ps -q api)"
docker compose exec -T api cat /sys/fs/cgroup/memory.peak /sys/fs/cgroup/memory.current
