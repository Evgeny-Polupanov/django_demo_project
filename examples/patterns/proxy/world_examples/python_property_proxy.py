"""
Пример паттерна Proxy в Python - property декоратор

Python's property декоратор - это встроенная форма прокси, которая позволяет
контролировать доступ к атрибутам класса, добавляя логику при чтении/записи.

Это демонстрация того, как property работает как прокси.
"""

from typing import Optional


# === Пример использования property как прокси ===

class Temperature:
    """Класс с property для контроля доступа к температуре"""
    
    def __init__(self, celsius: float = 0.0):
        self._celsius = celsius
        self._access_count = 0
        print(f"[Temperature] Инициализация с {celsius}°C")
    
    @property
    def celsius(self) -> float:
        """Прокси для чтения температуры в Цельсиях"""
        self._access_count += 1
        print(f"[Property Proxy] Чтение температуры (доступ #{self._access_count})")
        return self._celsius
    
    @celsius.setter
    def celsius(self, value: float):
        """Прокси для записи температуры в Цельсиях"""
        print(f"[Property Proxy] Запись температуры: {value}°C")
        if value < -273.15:
            raise ValueError("Температура не может быть ниже абсолютного нуля")
        self._celsius = value
        self._access_count = 0  # Сброс счетчика при изменении
    
    @property
    def fahrenheit(self) -> float:
        """Прокси для чтения температуры в Фаренгейтах (вычисляемое значение)"""
        print(f"[Property Proxy] Вычисление температуры в Фаренгейтах")
        return (self._celsius * 9/5) + 32
    
    @fahrenheit.setter
    def fahrenheit(self, value: float):
        """Прокси для записи температуры в Фаренгейтах"""
        print(f"[Property Proxy] Запись температуры в Фаренгейтах: {value}°F")
        self.celsius = (value - 32) * 5/9
    
    @property
    def access_count(self) -> int:
        """Счетчик обращений (только для чтения)"""
        return self._access_count


class BankAccount:
    """Класс с property для контроля доступа к балансу"""
    
    def __init__(self, initial_balance: float = 0.0):
        self._balance = initial_balance
        self._transaction_history: list[str] = []
        print(f"[BankAccount] Создан счет с балансом {initial_balance}")
    
    @property
    def balance(self) -> float:
        """Прокси для чтения баланса с логированием"""
        print(f"[Property Proxy] Чтение баланса")
        return self._balance
    
    @balance.setter
    def balance(self, value: float):
        """Прокси для записи баланса с валидацией и логированием"""
        print(f"[Property Proxy] Попытка установить баланс: {value}")
        
        if value < 0:
            raise ValueError("Баланс не может быть отрицательным")
        
        old_balance = self._balance
        self._balance = value
        
        # Логирование транзакции
        if value != old_balance:
            change = value - old_balance
            transaction = f"Баланс изменен: {old_balance} -> {value} (изменение: {change:+.2f})"
            self._transaction_history.append(transaction)
            print(f"[Property Proxy] {transaction}")
    
    @property
    def transaction_history(self) -> list[str]:
        """История транзакций (только для чтения)"""
        return self._transaction_history.copy()


class Config:
    """Класс с property для ленивой загрузки конфигурации"""
    
    def __init__(self):
        self._config_data: Optional[dict] = None
        print("[Config] Объект создан, конфигурация не загружена")
    
    def _load_config(self) -> dict:
        """Загрузка конфигурации (дорогая операция)"""
        print("[Property Proxy] Загрузка конфигурации из файла...")
        # Имитация загрузки из файла
        return {
            "database_url": "postgresql://localhost/mydb",
            "api_key": "secret_key_123",
            "timeout": 30,
            "max_connections": 100
        }
    
    @property
    def database_url(self) -> str:
        """Прокси для ленивой загрузки database_url"""
        if self._config_data is None:
            self._config_data = self._load_config()
        return self._config_data["database_url"]
    
    @property
    def api_key(self) -> str:
        """Прокси для ленивой загрузки api_key"""
        if self._config_data is None:
            self._config_data = self._load_config()
        return self._config_data["api_key"]
    
    @property
    def timeout(self) -> int:
        """Прокси для ленивой загрузки timeout"""
        if self._config_data is None:
            self._config_data = self._load_config()
        return self._config_data["timeout"]


def main():
    """Демонстрация property как прокси"""
    print("=== Демонстрация Proxy в Python (property) ===\n")
    
    # 1. Контроль доступа с валидацией
    print("1. Контроль доступа с валидацией (Temperature):")
    print("-" * 50)
    temp = Temperature(25.0)
    print(f"Температура в Цельсиях: {temp.celsius}°C")
    print(f"Температура в Фаренгейтах: {temp.fahrenheit}°F\n")
    
    temp.fahrenheit = 100
    print(f"После установки 100°F: {temp.celsius}°C\n")
    
    # 2. Логирование доступа
    print("2. Логирование доступа (BankAccount):")
    print("-" * 50)
    account = BankAccount(1000.0)
    print(f"Баланс: {account.balance}\n")
    
    account.balance = 1500.0
    account.balance = 1200.0
    print(f"\nИстория транзакций:")
    for transaction in account.transaction_history:
        print(f"  - {transaction}")
    print()
    
    # 3. Ленивая загрузка
    print("3. Ленивая загрузка (Config):")
    print("-" * 50)
    config = Config()
    print(f"database_url: {config.database_url}")
    print(f"api_key: {config.api_key}")
    print(f"timeout: {config.timeout}")


if __name__ == "__main__":
    main()

