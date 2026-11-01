from dataclasses import dataclass


class QuerySet:
    def __init__(self, model_class, filters: dict | None = None):
        self._model_class = model_class
        self._filters = filters or {}
        self._sql_query: str | None = None
        self._executed = False
        self._results: list | None = None
        self._build_query()

    def _build_query(self):
        table_name = self._model_class.__name__.lower()
        where_clause = ""
        if self._filters:
            conditions = [f"{k} = {v}" for k, v in self._filters.items()]
            where_clause = " WHERE " + " AND ".join(conditions)
        self._sql_query = f"SELECT * FROM {table_name}{where_clause}"
        print(f"[QuerySet] построен запрос (но не выполнен): {self._sql_query}")

    def _execute(self):
        if self._executed:
            return

        print(f"[QuerySet] Выполнение запроса: {self._sql_query}")
        self._results = self._model_class._fetch_from_db(self._filters)
        self._executed = True
        print(f"[QuerySet] Загружено записей: {len(self._results)}")

    def filter(self, **kwargs):
        new_filters = {**self._filters, **kwargs}
        return QuerySet(self._model_class, new_filters)

    def __iter__(self):
        self._execute()
        return iter(self._results)

    def __getitem__(self, key):
        self._execute()
        return self._results[key]

    def __len__(self):
        self._execute()
        return len(self._results)

    def __bool__(self):
        self._execute()
        return len(self._results) > 0

    def list(self) -> list:
        self._execute()
        return list(self._results)

    def first(self):
        self._execute()
        return self._results[0] if self._results else None

    def count(self):
        self._execute()
        return len(self._results)

    def __repr__(self):
        if self._executed:
            return f"<QuerySet [{len(self._results)} results]>"
        return f"<QuerySet (not executed): {self._sql_query}>"


@dataclass
class User:
    id: int
    username: str
    email: str
    is_active: bool = True

    @classmethod
    def objects(cls):
        return QuerySet(cls)

    @classmethod
    def _fetch_from_db(cls, filters: dict) -> list["User"]:
        all_users = [
            User(id=1, username="Alice", email="alice@test.com", is_active=True),
            User(id=2, username="Bob", email="bob@test.com", is_active=True),
            User(id=3, username="Charlie", email="charlie@test.com", is_active=False),
        ]

        result = all_users
        if "is_active" in filters:
            result = [u for u in result if u.is_active == filters["is_active"]]
        if "username" in filters:
            result = [u for u in result if u.username.lower() == filters["username"].lower()]
        return result


def main():
    queryset = User.objects()
    print(f"{queryset}\n")
    active_users = queryset.filter(is_active=True)
    for user in active_users:
        print(f"{user.username} - {user.email}")
    for user in active_users:
        print(f"{user.username}")
    new_queryset = User.objects().filter(is_active=True)
    print(f"Кол-во: {new_queryset.count()}")
    print(f"Первый: {new_queryset.first()}")
    print(f"Список: {new_queryset.list()}")

if __name__ == "__main__":
    main()
