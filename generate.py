"""Створює тестовий JSON приблизно на 1 ГБ, пишучи по одному запису."""
import json, sys

target = int(sys.argv[1]) if len(sys.argv) > 1 else 1024   # розмір у МБ
size, i = 0, 0
with open("/data/users.json" if len(sys.argv) < 3 else sys.argv[2], "w", encoding="utf-8") as f:
    f.write("[\n")
    while size < target * 1024 * 1024:
        i += 1
        row = {"id": i, "name": f"User {i}", "email": f"user{i}@example.com",
               "date_created": f"2026-{i % 12 + 1:02d}-{i % 28 + 1:02d}T12:00:00Z"}
        line = ("" if i == 1 else ",\n") + json.dumps(row)
        f.write(line)
        size += len(line)
    f.write("\n]\n")
print("Створено записів:", i)
