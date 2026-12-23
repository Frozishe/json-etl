# PostgreSQL на Alpine (малий образ) + Python без сторонніх бібліотек
FROM postgres:17-alpine
RUN apk add --no-cache python3
WORKDIR /app
COPY generate.py load.py run.sh ./
# прибираємо Windows-переноси рядків, інакше sh не запустить скрипт
RUN sed -i 's/\r$//' run.sh
USER postgres
ENTRYPOINT ["sh", "/app/run.sh"]
