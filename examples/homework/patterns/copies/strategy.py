import csv
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import xml.etree.ElementTree as ET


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
