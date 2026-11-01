# db_singleton.py
import sqlite3
from collections.abc import Iterable
from typing import Any


class Database:
    _instance = None
    _initialized = False

    def __new__(cls, dsn: str = ":memory:"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, dsn: str = ":memory:"):
        # гарантируем, что инициализация выполнится один раз
        if self.__class__._initialized:
            return
        self.dsn = dsn
        self.conn = sqlite3.connect(self.dsn)
        self.conn.row_factory = sqlite3.Row
        self.__class__._initialized = True

    def execute(self, sql: str, params: Iterable[Any] | None = None):
        cur = self.conn.cursor()
        cur.execute(sql, params or [])
        self.conn.commit()
        return cur

    def query_all(self, sql: str, params: Iterable[Any] | None = None):
        return self.execute(sql, params).fetchall()

    # Удобно иметь сброс для тестов/демо (НЕ для прода)
    @classmethod
    def _reset(cls):
        if cls._instance and getattr(cls._instance, "conn", None):
            cls._instance.conn.close()
        cls._instance = None
        cls._initialized = False


# --- Демонстрация ---
if __name__ == "__main__":
    db1 = Database(":memory:")         # создаст соединение
    db1.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT)")
    db1.execute("INSERT INTO users(name) VALUES (?)", ("Alice",))

    db2 = Database("will_be_ignored.db")  # тот же объект; dsn первого вызова «победил»
    rows = db2.query_all("SELECT * FROM users")
    print([dict(r) for r in rows])        # [{'id': 1, 'name': 'Alice'}]

    print(db1 is db2)                     # True
    print(db1.dsn, db2.dsn)               # :memory: :memory:
