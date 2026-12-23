#!/bin/sh
set -e
# 1. Створюємо базу та запускаємо PostgreSQL з економними налаштуваннями
[ -f "$PGDATA/PG_VERSION" ] || initdb -D "$PGDATA" >/dev/null
pg_ctl -D "$PGDATA" -w -l /tmp/pg.log start -o "-c listen_addresses='' \
 -c shared_buffers=16MB -c work_mem=1MB -c maintenance_work_mem=16MB \
 -c max_connections=5 -c max_wal_size=128MB -c min_wal_size=32MB \
 -c max_parallel_workers_per_gather=0 -c max_parallel_maintenance_workers=0 -c autovacuum=off"
# 2. Завантажуємо та перевіряємо дані
python3 /app/load.py /data/users.json
echo "Готово. Базу можна перевіряти через docker exec."
exec sleep infinity
