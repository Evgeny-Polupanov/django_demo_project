"""
До применения паттерна
"""

import csv
import json
from collections.abc import Iterable


Order = dict  # для краткости: {"id": 1, "total": 100.5, "created_at": datetime(...)}

def export_orders(orders: Iterable[Order], fmt: str, path: str) -> None:
    if fmt == "csv":
        f = open(path, "w", newline="", encoding="utf-8")
        writer = csv.writer(f)
        # специфичная логика формата
        writer.writerow(["id", "total", "created_at"])
        for o in orders:
            writer.writerow([o["id"], o["total"], o["created_at"].isoformat()])
        f.close()

    elif fmt == "jsonl":
        f = open(path, "w", encoding="utf-8")
        for o in orders:
            # специфичная логика формата
            row = {
                "id": o["id"],
                "total": float(o["total"]),
                "created_at": o["created_at"].isoformat(),
            }
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.close()

    else:
        raise ValueError(f"unknown fmt={fmt}")




"""
# Чем плох этот код?
Визуально плохо читается
Сложно тестировать
Даже если вынести логику экспорта в классы - всё равно нарушаем SOLID, проблемы те же

Снова вспомним SOLID, наш код нарушает:
- Наш export_orders невозможно "расширять" не меняя код
- Зависим от конкретных классов
"""
