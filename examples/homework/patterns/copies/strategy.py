import csv
import json
import xml.etree.ElementTree as ET
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ExportFormat(Enum):
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    PDF = "pdf"
    EXCEL = "excel"


@dataclass
class ExportData:
    data: list[dict[str, any]]
    filename: str
    metadata: dict[str, any] | None = None


class ExportStrategy(ABC):
    @abstractmethod
    def export(self, export_data: ExportData) -> bool:
        pass

    @abstractmethod
    def get_supported_format(self) -> ExportFormat:
        pass

    @abstractmethod
    def validate_data(self, data: list[dict[str, any]]) -> bool:
        pass


class JsonExportStrategy(ExportStrategy):
    def export(self, export_data: ExportData) -> bool:
        try:
            if not self.validate_data(export_data.data):
                print("[JsonExport] Invalid data format")
                return False

            output_data = {
                "export_info": {
                    "format": "JSON",
                    "timestamp": datetime.now().isoformat(),
                    "record_count": len(export_data.data),
                    "metadata": export_data.metadata or {},
                },
                "data": export_data.data,
            }

            filename = f"{export_data.filename}.json"
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)

            print(f"[JsonExport] Wrote {filename}")
            print(f"[JsonExport] {len(export_data.data)} records are written.")
            return True
        except Exception as e:
            print(f"[JsonExport] Export error: {e}")
            return False

    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.JSON

    def validate_data(self, data: list[dict[str, any]]) -> bool:
        return isinstance(data, list) and all(isinstance(item, dict) for item in data)


class CsvExportStrategy(ExportStrategy):
    def export(self, export_data: ExportData) -> bool:
        try:
            if not self.validate_data(export_data.data):
                print("[CsvExport] Invalid data format")
                return False

            if not export_data.data:
                print("[CsvExport] No export data")
                return False

            filename = f"{export_data.filename}.csv"
            fieldnames = list(export_data.data[0].keys())

            with open(filename, "w", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(export_data.data)

            print(f"[CsvExport] Wrote {filename}")
            print(f"[CsvExport] {len(export_data.data)} records are written.")
            return True
        except Exception as e:
            print(f"[CsvExport] Export error: {e}")
            return False

    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.CSV

    def validate_data(self, data: list[dict[str, any]]) -> bool:
        if not isinstance(data, list) or not data:
            return False

        first_keys = set(data[0].keys())
        return all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data)


class XmlExportStrategy(ExportStrategy):
    def export(self, export_data: ExportData) -> bool:
        try:
            if not self.validate_data(export_data.data):
                print("[XmlExport] Invalid data format")
                return False

            root = ET.Element("export")

            info = ET.SubElement(root, "export_info")
            ET.SubElement(info, "format").text = "XML"
            ET.SubElement(info, "timestamp").text = datetime.now().isoformat()
            ET.SubElement(info, "record_count").text = str(len(export_data.data))

            if export_data.metadata:
                metadata_elem = ET.SubElement(info, "metadata")
                for key, value in export_data.metadata.items():
                    ET.SubElement(metadata_elem, key).text = str(value)

            data_elem = ET.SubElement(root, "data")
            for i, record in enumerate(export_data.data):
                record_elem = ET.SubElement(data_elem, "record", id=str(i))
                for key, value in record.items():
                    ET.SubElement(record_elem, key).text = str(value)

            filename = f"{export_data.filename}.xml"
            tree = ET.ElementTree(root)
            tree.write(filename, encoding="utf-8", xml_declaration=True)

            print(f"[XmlExport] Wrote {filename}")
            print(f"[XmlExport] {len(export_data.data)} records are written.")
            return True
        except Exception as e:
            print(f"[XmlExport] Export error: {e}")
            return False

    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.XML

    def validate_data(self, data: list[dict[str, any]]) -> bool:
        if not isinstance(data, list):
            return False

        for item in data:
            if not isinstance(item, dict):
                return False
            for key, value in item.items():
                if not isinstance(value, (str, int, float, bool, type(None))):
                    return False

        return True


class PdfExportStrategy(ExportStrategy):
    def export(self, export_data: ExportData) -> bool:
        try:
            if not self.validate_data(export_data.data):
                print("[PdfExport] Invalid data format")
                return False

            filename = f"{export_data.filename}.pdf"

            with open(filename, "w", encoding="utf-8") as f:
                f.write("PDF Export Simulation\n")
                f.write("=" * 50 + "\n")
                f.write("Export info:\n")
                f.write("Format: PDF\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Record count: {len(export_data.data)}\n")
                if export_data.metadata:
                    f.write(f"Metadata: {export_data.metadata}\n")
                f.write("\nData:\n")
                f.write("-" * 50 + "\n")

                for i, record in enumerate(export_data.data):
                    f.write(f"Record {i + 1}:\n")
                    for key, value in record.items():
                        f.write(f"{key}: {value}\n")
                    f.write("\n")

            print(f"[PdfExport] Wrote {filename}")
            print(f"[PdfExport] {len(export_data.data)} records are written.")
            return True
        except Exception as e:
            print(f"[PdfExport] Export error: {e}")
            return False

    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.PDF

    def validate_data(self, data: list[dict[str, any]]) -> bool:
        return isinstance(data, list) and all(isinstance(item, dict) for item in data)


class ExcelExportStrategy(ExportStrategy):
    def export(self, export_data: ExportData) -> bool:
        try:
            if not self.validate_data(export_data.data):
                print("[ExcelExport] Invalid data format")
                return False

            filename = f"{export_data.filename}.xlsx"

            csv_filename = f"{export_data.filename}_excel_simulation.csv"
            if export_data.data:
                fieldnames = list(export_data.data[0].keys())
                with open(csv_filename, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(export_data.data)

            print(f"[ExcelExport] Wrote {filename} (simulation: {csv_filename})")
            print(f"[ExcelExport] {len(export_data.data)} records are written.")
            return True
        except Exception as e:
            print(f"[ExcelExport] Export error: {e}")
            return False

    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.EXCEL

    def validate_data(self, data: list[dict[str, any]]) -> bool:
        if not isinstance(data, list) or not data:
            return False

        first_keys = set(data[0].keys())
        return all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data)


class DataExporter:
    def __init__(self, strategy: ExportStrategy | None = None):
        self._strategy = strategy
        self._export_history: list[dict[str, any]] = []

    def set_strategy(self, strategy: ExportStrategy):
        self._strategy = strategy
        print(f"[DataExporter] Strategy set to {strategy.__class__.__name__}")

    def get_current_strategy(self) -> ExportStrategy | None:
        return self._strategy

    def export_data(self, export_data: ExportData) -> bool:
        if not self._strategy:
            print("[DataExporter] No strategy set")
            return False

        print(f"[DataExporter] Exporting data in {self._strategy.get_supported_format().value}")

        success = self._strategy.export(export_data)

        self._export_history.append({
            "timestamp": datetime.now(),
            "strategy": self._strategy.__class__.__name__,
            "format": self._strategy.get_supported_format().value,
            "filename": export_data.filename,
            "record_count": len(export_data.data),
            "success": success,
        })

        return success

    def get_export_history(self) -> list[dict[str, any]]:
        return self._export_history.copy()

    def get_supported_formats(self) -> list[ExportFormat]:
        return [
            ExportFormat.JSON,
            ExportFormat.CSV,
            ExportFormat.XML,
            ExportFormat.PDF,
            ExportFormat.EXCEL,
        ]


class StrategyFactory:
    @staticmethod
    def create_strategy(format_type: ExportFormat) -> ExportStrategy:
        strategies = {
            ExportFormat.JSON: JsonExportStrategy,
            ExportFormat.CSV: CsvExportStrategy,
            ExportFormat.XML: XmlExportStrategy,
            ExportFormat.PDF: PdfExportStrategy,
            ExportFormat.EXCEL: ExcelExportStrategy,
        }

        strategy_class = strategies.get(format_type)
        if not strategy_class:
            raise ValueError(f"Unknown format: {format_type}")

        return strategy_class()


def main():
    test_data = [
        {"id": 1, "name": "Иван Петров", "email": "ivan@example.com", "age": 30, "department": "IT"},
        {"id": 2, "name": "Мария Сидорова", "email": "maria@example.com", "age": 25, "department": "HR"},
        {"id": 3, "name": "Алексей Козлов", "email": "alex@example.com", "age": 35, "department": "Finance"},
        {"id": 4, "name": "Елена Волкова", "email": "elena@example.com", "age": 28, "department": "Marketing"},
    ]

    export_data = ExportData(
        data=test_data,
        filename="employees",
        metadata={"company": "TechCorp", "exported_by": "admin"},
    )

    exporter = DataExporter()

    json_strategy = StrategyFactory.create_strategy(ExportFormat.JSON)
    exporter.set_strategy(json_strategy)
    exporter.export_data(export_data)

    csv_strategy = StrategyFactory.create_strategy(ExportFormat.CSV)
    exporter.set_strategy(csv_strategy)
    exporter.export_data(export_data)

    pdf_strategy = StrategyFactory.create_strategy(ExportFormat.PDF)
    exporter.set_strategy(pdf_strategy)
    exporter.export_data(export_data)

    xml_strategy = StrategyFactory.create_strategy(ExportFormat.XML)
    exporter.set_strategy(xml_strategy)
    exporter.export_data(export_data)

    excel_strategy = StrategyFactory.create_strategy(ExportFormat.EXCEL)
    exporter.set_strategy(excel_strategy)
    exporter.export_data(export_data)

    history = exporter.get_export_history()
    for record in history:
        status = "✓" if record["success"] else "✗"
        print(f"{status} {record["timestamp"].strftime("%H:%M:%S")} - {record["strategy"]} ({record["format"]}) - {record["record_count"]} records.")

    new_data = [
        {"product": "Laptop", "price": 1500, "stock": 10},
        {"product": "Mouse", "price": 25, "stock": 50},
        {"product": "Keyboard", "price": 75, "stock": 25},
    ]

    new_export_data = ExportData(
        data=new_data,
        filename="products",
        metadata={"category": "electronics"},
    )

    exporter.set_strategy(json_strategy)
    exporter.export_data(new_export_data)

    exporter.set_strategy(csv_strategy)
    exporter.export_data(new_export_data)

if __name__ == "__main__":
    main()
