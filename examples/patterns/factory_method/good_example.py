"""
Пример с правильным подходом.
"""
import csv
import json
from abc import ABC, abstractmethod
from collections.abc import Iterable
from datetime import datetime


Order = dict

# --- Продукт (интерфейс писателя) ---
class Writer(ABC):
    @abstractmethod
    def open(self, path: str) -> None: ...
    @abstractmethod
    def write_header(self, fields: list[str]) -> None: ...
    @abstractmethod
    def write_row(self, row: list[str]) -> None: ...
    @abstractmethod
    def close(self) -> None: ...

# --- Конкретные продукты ---
class CsvWriter(Writer):
    def __init__(self):
        self._f = None
        self._w = None
    def open(self, path: str) -> None:
        self._f = open(path, "w", newline="", encoding="utf-8")
        self._w = csv.writer(self._f)
    def write_header(self, fields: list[str]) -> None:
        self._w.writerow(fields)
    def write_row(self, row: list[str]) -> None:
        self._w.writerow(row)
    def close(self) -> None:
        self._f.close()

class JsonlWriter(Writer):
    def __init__(self):
        self._f = None
        self._fields: list[str] = []
    def open(self, path: str) -> None:
        self._f = open(path, "w", encoding="utf-8")
    def write_header(self, fields: list[str]) -> None:
        # у JSONL нет шапки — просто запомним порядок полей
        self._fields = fields
    def write_row(self, row: list[str]) -> None:
        obj = {name: value for name, value in zip(self._fields, row, strict=False)}
        self._f.write(json.dumps(obj, ensure_ascii=False) + "\n")
    def close(self) -> None:
        self._f.close()

# --- Создатель (бизнес-логика + фабричный метод) ---
class OrderExportService(ABC):
    def export(self, orders: Iterable[Order], path: str) -> None:
        fields = ["id", "total", "created_at"]
        w = self.create_writer()           # <-- фабричный метод
        w.open(path)
        w.write_header(fields)
        for o in orders:
            row = [
                str(o["id"]),
                f"{o['total']:.2f}",
                o["created_at"].isoformat(),
            ]
            w.write_row(row)
        w.close()

    @abstractmethod
    def create_writer(self) -> Writer: ...  # <-- «точка расширения»

# --- Конкретные фабрики ---
class CsvOrderExportService(OrderExportService):
    def create_writer(self) -> Writer:
        return CsvWriter()

class JsonlOrderExportService(OrderExportService):
    def create_writer(self) -> Writer:
        return JsonlWriter()

# --- Клиентский код (выбор фабрики один раз) ---
def get_export_service(fmt: str) -> OrderExportService:
    match fmt:
        case "csv": return CsvOrderExportService()
        case "jsonl": return JsonlOrderExportService()
        case _: raise ValueError(f"unknown fmt={fmt}")

# --- Демонстрация ---
orders = [
    {"id": 1, "total": 100.5, "created_at": datetime(2025, 1, 1, 12, 0)},
    {"id": 2, "total": 42, "created_at": datetime(2025, 1, 2, 8, 30)},
]

get_export_service("csv").export(orders, "orders.csv")
get_export_service("jsonl").export(orders, "orders.jsonl")

"""
Плюсы этого кода:
Мы реализуем бизнес логику только в одном месте, оставляя реализацию Writer конкретным классам. 
Мы абсолютно не зависим ни от одного конкретного класса. 
В таком случае код получается гибкий - нам нужно создать новый "writer", который реализует нужный интерфейс
и добавить наш новый класс в get_export_service
Снова вспомним SOLID, наш код главным образом реализует:
- Одна единственная ответственность у каждого класса/функции
- Открыт к расширению. Расширяется легко и очевидно
- Не зависим от конкретных классов, зависим от абстракции.
"""
