"""Потоково читає великий JSON-масив і заливає його в PostgreSQL через COPY."""
import csv, json, resource, subprocess, sys, time

CHUNK = 64 * 1024            # читаємо файл шматками по 64 КБ
MAX_OBJECT = 1024 * 1024     # захист: один запис не більший за 1 МБ


def read_array(path):
    """Генератор: віддає об'єкти по одному, не завантажуючи файл у пам'ять."""
    decoder = json.JSONDecoder()
    with open(path, encoding="utf-8-sig") as f:
        buf = f.read(CHUNK).lstrip()
        if not buf.startswith("["):
            raise ValueError("Файл має починатися з масиву [")
        pos = 1
        while True:
            while pos < len(buf) and buf[pos] in " \t\r\n,":
                pos += 1
            if pos < len(buf):
                if buf[pos] == "]":
                    return
                try:
                    obj, pos = decoder.raw_decode(buf, pos)
                    yield obj
                    continue
                except json.JSONDecodeError:
                    if len(buf) - pos > MAX_OBJECT:
                        raise
            more = f.read(CHUNK)          # запис обрізаний: дочитуємо
            if not more:
                raise ValueError("Файл обірваний або пошкоджений")
            buf, pos = buf[pos:] + more, 0


def psql(sql):
    return subprocess.run(["psql", "-v", "ON_ERROR_STOP=1", "-Atc", sql],
                          check=True, capture_output=True, text=True).stdout.strip()


def load(path):
    psql("DROP TABLE IF EXISTS users; CREATE TABLE users (id BIGINT NOT NULL, "
         "name TEXT NOT NULL, email TEXT NOT NULL, date_created TIMESTAMPTZ NOT NULL)")
    proc = subprocess.Popen(
        ["psql", "-v", "ON_ERROR_STOP=1", "-c", "COPY users FROM STDIN WITH (FORMAT csv)"],
        stdin=subprocess.PIPE, text=True, encoding="utf-8")
    count = id_sum = 0
    try:
        writer = csv.writer(proc.stdin)
        for u in read_array(path):
            writer.writerow((u["id"], u["name"], u["email"], u["date_created"]))
            count += 1
            id_sum += u["id"]
            if count % 500_000 == 0:
                print("Оброблено:", count, flush=True)
        proc.stdin.close()
    except BaseException:
        proc.kill()          # щоб у базі не залишилась половина даних
        raise
    if proc.wait() != 0:
        raise RuntimeError("COPY завершився з помилкою")
    psql("ALTER TABLE users ADD PRIMARY KEY (id)")    # також перевіряє дублікати
    return count, id_sum


if __name__ == "__main__":
    start = time.time()
    count, id_sum = load(sys.argv[1])
    db_count, db_sum = psql("SELECT count(*), coalesce(sum(id), 0) FROM users").split("|")
    ok = (int(db_count), int(db_sum)) == (count, id_sum)
    print(f"Записів у файлі: {count}, у базі: {db_count}")
    print("Перевірка кількості та суми id:", "OK" if ok else "ПОМИЛКА")
    print(psql("SELECT * FROM users ORDER BY id LIMIT 3"))
    print(f"Час: {time.time() - start:.0f} с")
    print(f"Пікова пам'ять Python: {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} МБ")
    for name in ("memory.peak", "memory.events"):    # статистика всього контейнера
        try:
            print(name, open(f"/sys/fs/cgroup/{name}").read().strip(), sep=":\n")
        except OSError:
            pass
    sys.exit(0 if ok else 1)
