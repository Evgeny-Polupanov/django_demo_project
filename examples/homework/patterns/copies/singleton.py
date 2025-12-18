import sqlite3
from collections.abc import Iterable


class Database:
    _instance = None
    _initialized = False

    def __new__(cls, dsn: str = ":memory:"):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, dsn: str = ":memory:"):
        if self.__class__._initialized:
            return
        self.dsn = dsn
        self.conn = sqlite3.connect(self.dsn)
        self.conn.row_factory = sqlite3.Row
        self.__class__._initialized = True

    def execute(self, sql: str, params: Iterable[any] | None = None):
        cur = self.conn.cursor()
        cur.execute(sql, params or [])
        self.conn.commit()
        return cur

    def query_all(self, sql: str, params: Iterable[any] | None = None):
        return self.execute(sql, params).fetchall()

    @classmethod
    def _reset(cls):
        if cls._instance and getattr(cls._instance, "conn", None):
            cls._instance.conn.close()
        cls._instance = None
        cls._initialized = False


if __name__ == "__main__":
    db1 = Database(":memory:")
    db1.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, name TEXT)")
    db1.execute("INSERT INTO users(name) VALUES (?)", params=("Alice",))

    db2 = Database("will_be_ignored.db")
    rows = db2.query_all("SELECT * FROM users")
    print([dict(r) for r in rows])

    print(db1 is db2)
    print(db1.dsn, db2.dsn)
