from typing import List, Dict, Any, Optional
from datetime import datetime
import json
import csv
import xml.etree.ElementTree as ET


class DataExporter:
    """Плохая реализация экспортера данных без паттерна Strategy"""
    
    def __init__(self):
        self.export_history: List[Dict[str, Any]] = []
        print("[DataExporter]: Экспортер данных инициализирован")
    
    def export_to_json(self, data: List[Dict[str, Any]], filename: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в JSON"""
        try:
            if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
                print(f"[DataExporter]: Неверный формат данных для JSON экспорта")
                return False
            
            output_data = {
                "export_info": {
                    "format": "JSON",
                    "timestamp": datetime.now().isoformat(),
                    "record_count": len(data),
                    "metadata": metadata or {}
                },
                "data": data
            }
            
            json_filename = f"{filename}.json"
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            
            print(f"[DataExporter]: Данные успешно экспортированы в {json_filename}")
            print(f"[DataExporter]: Экспортировано {len(data)} записей")
            
            # Записываем в историю
            self.export_history.append({
                "timestamp": datetime.now(),
                "format": "JSON",
                "filename": filename,
                "record_count": len(data),
                "success": True
            })
            
            return True
            
        except Exception as e:
            print(f"[DataExporter]: Ошибка при JSON экспорте: {e}")
            return False
    
    def export_to_csv(self, data: List[Dict[str, Any]], filename: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в CSV"""
        try:
            if not isinstance(data, list) or not data:
                print(f"[DataExporter]: Нет данных для CSV экспорта")
                return False
            
            # Проверяем, что все записи имеют одинаковую структуру
            first_keys = set(data[0].keys())
            if not all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data):
                print(f"[DataExporter]: Неверный формат данных для CSV экспорта")
                return False
            
            csv_filename = f"{filename}.csv"
            fieldnames = list(data[0].keys())
            
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            print(f"[DataExporter]: Данные успешно экспортированы в {csv_filename}")
            print(f"[DataExporter]: Экспортировано {len(data)} записей")
            
            # Записываем в историю
            self.export_history.append({
                "timestamp": datetime.now(),
                "format": "CSV",
                "filename": filename,
                "record_count": len(data),
                "success": True
            })
            
            return True
            
        except Exception as e:
            print(f"[DataExporter]: Ошибка при CSV экспорте: {e}")
            return False
    
    def export_to_xml(self, data: List[Dict[str, Any]], filename: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в XML"""
        try:
            if not isinstance(data, list):
                print(f"[DataExporter]: Неверный формат данных для XML экспорта")
                return False
            
            # Проверяем, что данные можно сериализовать в XML
            for item in data:
                if not isinstance(item, dict):
                    print(f"[DataExporter]: Неверный формат данных для XML экспорта")
                    return False
                for key, value in item.items():
                    if not isinstance(value, (str, int, float, bool, type(None))):
                        print(f"[DataExporter]: Неверный формат данных для XML экспорта")
                        return False
            
            root = ET.Element("export")
            
            # Добавляем метаданные
            info = ET.SubElement(root, "export_info")
            ET.SubElement(info, "format").text = "XML"
            ET.SubElement(info, "timestamp").text = datetime.now().isoformat()
            ET.SubElement(info, "record_count").text = str(len(data))
            
            if metadata:
                metadata_elem = ET.SubElement(info, "metadata")
                for key, value in metadata.items():
                    ET.SubElement(metadata_elem, key).text = str(value)
            
            # Добавляем данные
            data_elem = ET.SubElement(root, "data")
            for i, record in enumerate(data):
                record_elem = ET.SubElement(data_elem, "record", id=str(i))
                for key, value in record.items():
                    ET.SubElement(record_elem, key).text = str(value)
            
            xml_filename = f"{filename}.xml"
            tree = ET.ElementTree(root)
            tree.write(xml_filename, encoding='utf-8', xml_declaration=True)
            
            print(f"[DataExporter]: Данные успешно экспортированы в {xml_filename}")
            print(f"[DataExporter]: Экспортировано {len(data)} записей")
            
            # Записываем в историю
            self.export_history.append({
                "timestamp": datetime.now(),
                "format": "XML",
                "filename": filename,
                "record_count": len(data),
                "success": True
            })
            
            return True
            
        except Exception as e:
            print(f"[DataExporter]: Ошибка при XML экспорте: {e}")
            return False
    
    def export_to_pdf(self, data: List[Dict[str, Any]], filename: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в PDF"""
        try:
            if not isinstance(data, list) or not all(isinstance(item, dict) for item in data):
                print(f"[DataExporter]: Неверный формат данных для PDF экспорта")
                return False
            
            # Симуляция экспорта в PDF
            pdf_filename = f"{filename}.pdf"
            
            # Создаем простой текстовый файл как симуляцию PDF
            with open(pdf_filename, 'w', encoding='utf-8') as f:
                f.write("PDF Export Simulation\n")
                f.write("=" * 50 + "\n")
                f.write(f"Export Info:\n")
                f.write(f"Format: PDF\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n")
                f.write(f"Record Count: {len(data)}\n")
                if metadata:
                    f.write(f"Metadata: {metadata}\n")
                f.write("\nData:\n")
                f.write("-" * 30 + "\n")
                
                for i, record in enumerate(data):
                    f.write(f"Record {i + 1}:\n")
                    for key, value in record.items():
                        f.write(f"  {key}: {value}\n")
                    f.write("\n")
            
            print(f"[DataExporter]: Данные успешно экспортированы в {pdf_filename}")
            print(f"[DataExporter]: Экспортировано {len(data)} записей")
            
            # Записываем в историю
            self.export_history.append({
                "timestamp": datetime.now(),
                "format": "PDF",
                "filename": filename,
                "record_count": len(data),
                "success": True
            })
            
            return True
            
        except Exception as e:
            print(f"[DataExporter]: Ошибка при PDF экспорте: {e}")
            return False
    
    def export_to_excel(self, data: List[Dict[str, Any]], filename: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в Excel"""
        try:
            if not isinstance(data, list) or not data:
                print(f"[DataExporter]: Нет данных для Excel экспорта")
                return False
            
            # Проверяем, что все записи имеют одинаковую структуру
            first_keys = set(data[0].keys())
            if not all(isinstance(item, dict) and set(item.keys()) == first_keys for item in data):
                print(f"[DataExporter]: Неверный формат данных для Excel экспорта")
                return False
            
            # Симуляция экспорта в Excel
            excel_filename = f"{filename}.xlsx"
            csv_filename = f"{filename}_excel_simulation.csv"
            
            fieldnames = list(data[0].keys())
            with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            
            print(f"[DataExporter]: Данные успешно экспортированы в {excel_filename} (симуляция: {csv_filename})")
            print(f"[DataExporter]: Экспортировано {len(data)} записей")
            
            # Записываем в историю
            self.export_history.append({
                "timestamp": datetime.now(),
                "format": "EXCEL",
                "filename": filename,
                "record_count": len(data),
                "success": True
            })
            
            return True
            
        except Exception as e:
            print(f"[DataExporter]: Ошибка при Excel экспорте: {e}")
            return False
    
    def export_data(self, data: List[Dict[str, Any]], filename: str, format_type: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Экспортирует данные в указанном формате"""
        # Множественные условные операторы для выбора алгоритма
        if format_type.lower() == "json":
            return self.export_to_json(data, filename, metadata)
        elif format_type.lower() == "csv":
            return self.export_to_csv(data, filename, metadata)
        elif format_type.lower() == "xml":
            return self.export_to_xml(data, filename, metadata)
        elif format_type.lower() == "pdf":
            return self.export_to_pdf(data, filename, metadata)
        elif format_type.lower() == "excel":
            return self.export_to_excel(data, filename, metadata)
        else:
            print(f"[DataExporter]: Неподдерживаемый формат: {format_type}")
            return False
    
    def get_export_history(self) -> List[Dict[str, Any]]:
        """Возвращает историю экспортов"""
        return self.export_history.copy()
    
    def get_supported_formats(self) -> List[str]:
        """Возвращает список поддерживаемых форматов"""
        return ["json", "csv", "xml", "pdf", "excel"]


# Демонстрация использования
def main():
    print("=== Демонстрация плохой реализации без паттерна Strategy ===\n")
    
    # Подготавливаем тестовые данные
    test_data = [
        {"id": 1, "name": "Иван Петров", "email": "ivan@example.com", "age": 30, "department": "IT"},
        {"id": 2, "name": "Мария Сидорова", "email": "maria@example.com", "age": 25, "department": "HR"},
        {"id": 3, "name": "Алексей Козлов", "email": "alex@example.com", "age": 35, "department": "Finance"},
        {"id": 4, "name": "Елена Волкова", "email": "elena@example.com", "age": 28, "department": "Marketing"}
    ]
    
    metadata = {"company": "TechCorp", "exported_by": "admin"}
    
    # Создаем экспортер
    exporter = DataExporter()
    
    print("--- Экспорт в различных форматах ---\n")
    
    # Экспорт в JSON
    exporter.export_data(test_data, "employees", "json", metadata)
    print()
    
    # Экспорт в CSV
    exporter.export_data(test_data, "employees", "csv", metadata)
    print()
    
    # Экспорт в XML
    exporter.export_data(test_data, "employees", "xml", metadata)
    print()
    
    # Экспорт в PDF
    exporter.export_data(test_data, "employees", "pdf", metadata)
    print()
    
    # Экспорт в Excel
    exporter.export_data(test_data, "employees", "excel", metadata)
    print()
    
    # Показываем историю экспортов
    print("--- История экспортов ---")
    history = exporter.get_export_history()
    for record in history:
        status = "✓" if record["success"] else "✗"
        print(f"{status} {record['timestamp'].strftime('%H:%M:%S')} - {record['format']} - {record['record_count']} записей")
    
    print("\n--- Демонстрация с новыми данными ---")
    
    # Создаем новые данные
    new_data = [
        {"product": "Laptop", "price": 1500, "stock": 10},
        {"product": "Mouse", "price": 25, "stock": 50},
        {"product": "Keyboard", "price": 75, "stock": 25}
    ]
    
    new_metadata = {"category": "electronics"}
    
    # Экспортируем в JSON
    exporter.export_data(new_data, "products", "json", new_metadata)
    print()
    
    # Экспортируем в CSV
    exporter.export_data(new_data, "products", "csv", new_metadata)
    print()
    
    # Пытаемся экспортировать в неподдерживаемом формате
    exporter.export_data(new_data, "products", "yaml", new_metadata)


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Множественные условные операторы:
   - Длинная цепочка if-elif в методе export_data
   - Сложно понять, какие форматы поддерживаются
   - При добавлении нового формата нужно изменять метод

2. Дублирование кода:
   - Одинаковая логика валидации повторяется в каждом методе
   - Дублирование логики записи в историю
   - Сложно поддерживать консистентность

3. Нарушение принципа единственной ответственности:
   - Класс DataExporter знает о всех форматах экспорта
   - Смешана бизнес-логика с логикой экспорта
   - Сложно тестировать отдельные форматы

4. Сложность расширения:
   - Добавление нового формата требует изменения существующего кода
   - Сложно добавить новые алгоритмы экспорта
   - Высокий риск внесения ошибок при изменениях

5. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации
   - Каждое изменение требует правки существующего кода

6. Сложность тестирования:
   - Нужно тестировать все форматы в одном классе
   - Сложно изолировать тестирование отдельных форматов
   - Высокая связанность между тестами

7. Плохая читаемость:
   - Методы становятся очень длинными
   - Сложно понять логику каждого формата экспорта
   - Высокий cognitive load при чтении кода

8. Отсутствие инкапсуляции:
   - Логика экспорта не инкапсулирована
   - Сложно переиспользовать алгоритмы экспорта
   - Нарушение принципа инкапсуляции

9. Сложность управления:
   - Сложно изменить логику конкретного формата
   - Нет возможности легко отключить определенные форматы
   - Сложно добавить новые параметры экспорта

10. Отсутствие гибкости:
    - Нельзя легко менять алгоритмы во время выполнения
    - Сложно создавать комбинации алгоритмов
    - Нет поддержки динамического выбора стратегии
"""
