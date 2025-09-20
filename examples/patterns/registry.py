
class ServiceRegistry:
    def __init__(self):
        self._services = {}

    def register(self, name: str, service):
        print(f"[Реестр]: Регистрирую сервис '{name}'")
        self._services[name] = service

    def get(self, name: str):
        if name not in self._services:
            raise ValueError(f"Сервис с именем '{name}' не найден в реестре.")
        return self._services[name]

# Создаем глобальный экземпляр реестра (часто реализуется как Singleton)
registry = ServiceRegistry()
