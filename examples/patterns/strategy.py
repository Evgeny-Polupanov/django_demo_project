from abc import ABC, abstractmethod
from typing import List


# --- Интерфейс Стратегии ---
class ExportStrategy(ABC):
    @abstractmethod
    def export(self, data: List[dict]):
        pass


# --- Конкретные Стратегии ---
class JsonExportStrategy(ExportStrategy):
    def export(self, data: List[dict]):
        print("Экспорт данных в JSON...")
        # import json; json.dumps(data)


class CsvExportStrategy(ExportStrategy):
    def export(self, data: List[dict]):
        print("Экспорт данных в CSV...")
        # import csv; ...


# --- Контекст, который использует стратегию ---
class DataExporter:
    def __init__(self, strategy: ExportStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: ExportStrategy):
        self._strategy = strategy

    def export_data(self, data: List[dict]):
        # Контекст делегирует работу выбранной стратегии
        self._strategy.export(data)


# --- Использование ---
data_to_export = [{"user": "John"}, {"user": "Jane"}]

# Экспортируем в JSON
exporter = DataExporter(JsonExportStrategy())
exporter.export_data(data_to_export)

# В любой момент можем поменять стратегию, не меняя класс DataExporter
exporter.set_strategy(CsvExportStrategy())
exporter.export_data(data_to_export)