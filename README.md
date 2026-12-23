# Завантаження ~1 ГБ JSON у PostgreSQL з лімітом 100 МБ RAM

Команди (PowerShell, у папці json-etl, Docker Desktop запущений):

    docker build -t json-etl .
    docker run --rm -u root -v "${PWD}/data:/data" --entrypoint python3 json-etl /app/generate.py
    docker run -d --init --name etl --memory=100m --memory-swap=100m -v "${PWD}/data:/data:ro" json-etl
    docker logs -f etl

## Перевірка
    docker stats etl --no-stream
    docker inspect etl --format "{{.State.OOMKilled}}"
    docker exec etl psql -c "SELECT count(*), min(id), max(id) FROM users"

Очистити: docker rm -f -v etl
