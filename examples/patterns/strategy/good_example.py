from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import json
import csv
import xml.etree.ElementTree as ET
from datetime import datetime


class ExportFormat(Enum):
    """Форматы экспорта"""
    JSON = "json"
    CSV = "csv"
    XML = "xml"
    PDF = "pdf"
    EXCEL = "excel"


@dataclass
class ExportData:
    """Данные для экспорта"""
    data: List[Dict[str, Any]]
    filename: str
    metadata: Optional[Dict[str, Any]] = None


class ExportStrategy(ABC):
    """Абстрактная стратегия экспорта"""
    
    @abstractmethod
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в определенном формате"""
        pass
    
    @abstractmethod
    def get_supported_format(self) -> ExportFormat:
        """Возвращает поддерживаемый формат"""
        pass
    
    @abstractmethod
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет корректность данных для экспорта"""
        pass


class JsonExportStrategy(ExportStrategy):
    """Стратегия экспорта в JSON"""
    
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в JSON"""
        try:
            if not self.validate_data(export_data.data):
                print(f"[JsonExport]: Неверный формат данных для экспорта")
                return False
            
            output_data = {
                "export_info": {
                    "format": "JSON",
                    "timestamp": datetime.now().isoformat(),
                    "record_count": len(export_data.data),
                    "metadata": export_data.metadata or {}
                },
                "data": export_data.data
            }
            
            filename = f"{export_data.filename}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            
            print(f"[JsonExport]: Данные успешно экспортированы в {filename}")
            print(f"[JsonExport]: Экспортировано {len(export_data.data)} записей")
            return True
            
        except Exception as e:
            print(f"[JsonExport]: Ошибка при экспорте: {e}")
            return False
    
    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.JSON
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет, что данные являются списком словарей"""
        return isinstance(data, list) and all(isinstance(item, dict) for item in data)


class CsvExportStrategy(ExportStrategy):
    """Стратегия экспорта в CSV"""
    
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в CSV"""
        try:
            if not self.validate_data(export_data.data):
                print(f"[CsvExport]: Неверный формат данных для экспорта")
                return False
            
            if not export_data.data:
                print(f"[CsvExport]: Нет данных для экспорта")
                return False
            
            filename = f"{export_data.filename}.csv"
            fieldnames = list(export_data.data[0].keys())
            
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(export_data.data)
            
            print(f"[CsvExport]: Данные успешно экспортированы в {filename}")
            print(f"[CsvExport]: Экспортировано {len(export_data.data)} записей")
            return True
            
        except Exception as e:
            print(f"[CsvExport]: Ошибка при экспорте: {e}")
            return False
    
    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.CSV
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет, что данные имеют одинаковую структуру"""
        if not isinstance(data, list) or not data:
            return False
        
        first_keys = set(data[0].keys())
        return all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data)


class XmlExportStrategy(ExportStrategy):
    """Стратегия экспорта в XML"""
    
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в XML"""
        try:
            if not self.validate_data(export_data.data):
                print(f"[XmlExport]: Неверный формат данных для экспорта")
                return False
            
            root = ET.Element("export")
            
            # Добавляем метаданные
            info = ET.SubElement(root, "export_info")
            ET.SubElement(info, "format").text = "XML"
            ET.SubElement(info, "timestamp").text = datetime.now().isoformat()
            ET.SubElement(info, "record_count").text = str(len(export_data.data))
            
            if export_data.metadata:
                metadata_elem = ET.SubElement(info, "metadata")
                for key, value in export_data.metadata.items():
                    ET.SubElement(metadata_elem, key).text = str(value)
            
            # Добавляем данные
            data_elem = ET.SubElement(root, "data")
            for i, record in enumerate(export_data.data):
                record_elem = ET.SubElement(data_elem, "record", id=str(i))
                for key, value in record.items():
                    ET.SubElement(record_elem, key).text = str(value)
            
            filename = f"{export_data.filename}.xml"
            tree = ET.ElementTree(root)
            tree.write(filename, encoding='utf-8', xml_declaration=True)
            
            print(f"[XmlExport]: Данные успешно экспортированы в {filename}")
            print(f"[XmlExport]: Экспортировано {len(export_data.data)} записей")
            return True
            
        except Exception as e:
            print(f"[XmlExport]: Ошибка при экспорте: {e}")
            return False
    
    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.XML
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет, что данные можно сериализовать в XML"""
        if not isinstance(data, list):
            return False
        
        for item in data:
            if not isinstance(item, dict):
                return False
            for key, value in item.items():
                # XML не поддерживает сложные типы
                if not isinstance(value, (str, int, float, bool, type(None))):
                    return False
        
        return True


class PdfExportStrategy(ExportStrategy):
    """Стратегия экспорта в PDF"""
    
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в PDF"""
        try:
            if not self.validate_data(export_data.data):
                print(f"[PdfExport]: Неверный формат данных для экспорта")
                return False
            
            # Симуляция экспорта в PDF (в реальности использовался бы библиотека типа reportlab)
            filename = f"{export_data.filename}.pdf"
            
            # Создаем простой текстовый файл как симуляцию PDF
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("PDF Export Simulation\n")
                f.write("=" * 50 + "\n")
                f.write(f"Export Info:\n")
                f.write(f"Format: PDF\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Record Count: {len(export_data.data)}\n")
                if export_data.metadata:
                    f.write(f"Metadata: {export_data.metadata}\n")
                f.write("\nData:\n")
                f.write("-" * 30 + "\n")
                
                for i, record in enumerate(export_data.data):
                    f.write(f"Record {i + 1}:\n")
                    for key, value in record.items():
                        f.write(f"  {key}: {value}\n")
                    f.write("\n")
            
            print(f"[PdfExport]: Данные успешно экспортированы в {filename}")
            print(f"[PdfExport]: Экспортировано {len(export_data.data)} записей")
            return True
            
        except Exception as e:
            print(f"[PdfExport]: Ошибка при экспорте: {e}")
            return False
    
    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.PDF
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет данные для PDF экспорта"""
        return isinstance(data, list) and all(isinstance(item, dict) for item in data)


class ExcelExportStrategy(ExportStrategy):
    """Стратегия экспорта в Excel"""
    
    def export(self, export_data: ExportData) -> bool:
        """Экспортирует данные в Excel"""
        try:
            if not self.validate_data(export_data.data):
                print(f"[ExcelExport]: Неверный формат данных для экспорта")
                return False
            
            # Симуляция экспорта в Excel (в реальности использовался бы openpyxl или xlsxwriter)
            filename = f"{export_data.filename}.xlsx"
            
            # Создаем простой CSV файл как симуляцию Excel
            csv_filename = f"{export_data.filename}_excel_simulation.csv"
            if export_data.data:
                fieldnames = list(export_data.data[0].keys())
                with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(export_data.data)
            
            print(f"[ExcelExport]: Данные успешно экспортированы в {filename} (симуляция: {csv_filename})")
            print(f"[ExcelExport]: Экспортировано {len(export_data.data)} записей")
            return True
            
        except Exception as e:
            print(f"[ExcelExport]: Ошибка при экспорте: {e}")
            return False
    
    def get_supported_format(self) -> ExportFormat:
        return ExportFormat.EXCEL
    
    def validate_data(self, data: List[Dict[str, Any]]) -> bool:
        """Проверяет данные для Excel экспорта"""
        if not isinstance(data, list) or not data:
            return False
        
        first_keys = set(data[0].keys())
        return all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data)


class DataExporter:
    """Контекст, использующий стратегии экспорта"""
    
    def __init__(self, strategy: Optional[ExportStrategy] = None):
        self._strategy = strategy
        self._export_history: List[Dict[str, Any]] = []
        print("[DataExporter]: Экспортер данных инициализирован")
    
    def set_strategy(self, strategy: ExportStrategy) -> None:
        """Устанавливает стратегию экспорта"""
        self._strategy = strategy
        print(f"[DataExporter]: Установлена стратегия экспорта: {strategy.__class__.__name__}")
    
    def get_current_strategy(self) -> Optional[ExportStrategy]:
        """Возвращает текущую стратегию"""
        return self._strategy
    
    def export_data(self, export_data: ExportData) -> bool:
        """Экспортирует данные используя текущую стратегию"""
        if not self._strategy:
            print("[DataExporter]: Стратегия экспорта не установлена")
            return False
        
        print(f"[DataExporter]: Начинаю экспорт данных в формате {self._strategy.get_supported_format().value}")
        
        success = self._strategy.export(export_data)
        
        # Записываем в историю
        self._export_history.append({
            "timestamp": datetime.now(),
            "strategy": self._strategy.__class__.__name__,
            "format": self._strategy.get_supported_format().value,
            "filename": export_data.filename,
            "record_count": len(export_data.data),
            "success": success
        })
        
        return success
    
    def get_export_history(self) -> List[Dict[str, Any]]:
        """Возвращает историю экспортов"""
        return self._export_history.copy()
    
    def get_supported_formats(self) -> List[ExportFormat]:
        """Возвращает список поддерживаемых форматов"""
        return [ExportFormat.JSON, ExportFormat.CSV, ExportFormat.XML, ExportFormat.PDF, ExportFormat.EXCEL]


class StrategyFactory:
    """Фабрика для создания стратегий экспорта"""
    
    @staticmethod
    def create_strategy(format_type: ExportFormat) -> ExportStrategy:
        """Создает стратегию экспорта по типу формата"""
        strategies = {
            ExportFormat.JSON: JsonExportStrategy,
            ExportFormat.CSV: CsvExportStrategy,
            ExportFormat.XML: XmlExportStrategy,
            ExportFormat.PDF: PdfExportStrategy,
            ExportFormat.EXCEL: ExcelExportStrategy
        }
        
        strategy_class = strategies.get(format_type)
        if not strategy_class:
            raise ValueError(f"Неподдерживаемый формат экспорта: {format_type}")
        
        return strategy_class()


# Демонстрация использования
def main():
    print("=== Демонстрация хорошей реализации с паттерном Strategy ===\n")
    
    # Подготавливаем тестовые данные
    test_data = [
        {"id": 1, "name": "Иван Петров", "email": "ivan@example.com", "age": 30, "department": "IT"},
        {"id": 2, "name": "Мария Сидорова", "email": "maria@example.com", "age": 25, "department": "HR"},
        {"id": 3, "name": "Алексей Козлов", "email": "alex@example.com", "age": 35, "department": "Finance"},
        {"id": 4, "name": "Елена Волкова", "email": "elena@example.com", "age": 28, "department": "Marketing"}
    ]
    
    export_data = ExportData(
        data=test_data,
        filename="employees",
        metadata={"company": "TechCorp", "exported_by": "admin"}
    )
    
    # Создаем экспортер
    exporter = DataExporter()
    
    print("--- Экспорт в различных форматах ---\n")
    
    # Экспорт в JSON
    json_strategy = StrategyFactory.create_strategy(ExportFormat.JSON)
    exporter.set_strategy(json_strategy)
    exporter.export_data(export_data)
    print()
    
    # Экспорт в CSV
    csv_strategy = StrategyFactory.create_strategy(ExportFormat.CSV)
    exporter.set_strategy(csv_strategy)
    exporter.export_data(export_data)
    print()
    
    # Экспорт в XML
    xml_strategy = StrategyFactory.create_strategy(ExportFormat.XML)
    exporter.set_strategy(xml_strategy)
    exporter.export_data(export_data)
    print()
    
    # Экспорт в PDF
    pdf_strategy = StrategyFactory.create_strategy(ExportFormat.PDF)
    exporter.set_strategy(pdf_strategy)
    exporter.export_data(export_data)
    print()
    
    # Экспорт в Excel
    excel_strategy = StrategyFactory.create_strategy(ExportFormat.EXCEL)
    exporter.set_strategy(excel_strategy)
    exporter.export_data(export_data)
    print()
    
    # Показываем историю экспортов
    print("--- История экспортов ---")
    history = exporter.get_export_history()
    for record in history:
        status = "✓" if record["success"] else "✗"
        print(f"{status} {record['timestamp'].strftime('%H:%M:%S')} - {record['strategy']} ({record['format']}) - {record['record_count']} записей")
    
    print("\n--- Демонстрация смены стратегии во время выполнения ---")
    
    # Создаем новые данные
    new_data = [
        {"product": "Laptop", "price": 1500, "stock": 10},
        {"product": "Mouse", "price": 25, "stock": 50},
        {"product": "Keyboard", "price": 75, "stock": 25}
    ]
    
    new_export_data = ExportData(
        data=new_data,
        filename="products",
        metadata={"category": "electronics"}
    )
    
    # Экспортируем в JSON
    exporter.set_strategy(json_strategy)
    exporter.export_data(new_export_data)
    print()
    
    # Меняем стратегию на CSV
    exporter.set_strategy(csv_strategy)
    exporter.export_data(new_export_data)


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном Strategy:

1. Устранение условных операторов:
   - Нет длинных if-elif цепочек для выбора алгоритма
   - Логика выбора алгоритма инкапсулирована
   - Код становится более читаемым

2. Легкость добавления новых алгоритмов:
   - Новый алгоритм = новый класс стратегии
   - Не нужно изменять существующий код
   - Соблюдается принцип открытости/закрытости

3. Переключение алгоритмов во время выполнения:
   - Можно менять стратегию динамически
   - Гибкость в использовании
   - Поддержка различных сценариев

4. Инкапсуляция алгоритмов:
   - Каждый алгоритм в отдельном классе
   - Легко тестировать каждый алгоритм изолированно
   - Соблюдается принцип единственной ответственности

5. Переиспользование алгоритмов:
   - Стратегии можно использовать в разных контекстах
   - Легко создавать комбинации алгоритмов
   - Соблюдается принцип DRY

6. Соблюдение SOLID принципов:
   - Single Responsibility: каждый класс стратегии отвечает за один алгоритм
   - Open/Closed: легко добавлять новые стратегии
   - Liskov Substitution: все стратегии взаимозаменяемы
   - Interface Segregation: интерфейс стратегии содержит только нужные методы
   - Dependency Inversion: контекст зависит от абстракции стратегии

7. Упрощение тестирования:
   - Каждую стратегию можно тестировать отдельно
   - Легко мокать стратегии для тестирования контекста
   - Низкая связанность между тестами

8. Гибкость конфигурации:
   - Можно настраивать поведение через выбор стратегии
   - Поддержка различных режимов работы
   - Легко адаптировать под требования

9. Читаемость кода:
   - Логика каждого алгоритма четко отделена
   - Легко понять, какие алгоритмы доступны
   - Низкий cognitive load при чтении кода

10. Масштабируемость:
    - Легко добавлять новые форматы экспорта
    - Простое управление сложностью
    - Поддержка расширения функциональности
"""
