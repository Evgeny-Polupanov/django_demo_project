from __future__ import annotations
from dataclasses import dataclass, replace
from typing import Callable, Generic, TypeVar, Union

T = TypeVar("T")
U = TypeVar("U")

# --- Result (Ok / Err) ---
class Result(Generic[T]):
    """
    Базовый тип-обёртка результата шага пайплайна.
    Идея: явным образом кодировать «успех» (Ok) или «ошибку» (Err),
    чтобы удобно строить цепочки без try/except на каждом шаге.
    """

    def is_ok(self) -> bool:
        """Вернёт True, если результат успешный (Ok), иначе False (Err)."""
        ...

    def unwrap(self) -> T:
        """
        Достаёт значение из успешного результата.
        Если это Err — выбросит исходное исключение.
        Используйте, когда вы *уверены*, что это Ok.
        """
        ...

    def unwrap_or(self, default: T) -> T:
        """
        Достаёт значение из Ok, либо возвращает default для Err.
        Удобно, когда есть «безопасное» значение по умолчанию.
        """
        ...

    def unwrap_or_raise(self) -> T:
        """
        То же, что unwrap(), но по смыслу явно подчёркивает:
        если Err — немедленно пробрасываем исключение.
        """
        ...


class Ok(Result[T]):
    """
    Успешный результат. Хранит вычисленное значение (value).
    Все методы доступа возвращают value, исключений не бросают.
    """
    def __init__(self, value: T):
        # Сохраняем успешное значение.
        self.value = value

    def is_ok(self) -> bool:
        # Для Ok всегда True.
        return True

    def unwrap(self) -> T:
        # Возвращаем значение без проверок.
        return self.value

    def unwrap_or(self, default: T) -> T:
        # Игнорируем default, так как результат успешный.
        return self.value

    def unwrap_or_raise(self) -> T:
        # Ничего не бросаем — возвращаем значение.
        return self.value

    def __repr__(self):
        # Удобное строковое представление для логов/отладки.
        return f"Ok({self.value!r})"


class Err(Result[T]):
    """
    Неуспешный результат. Хранит исходное исключение (error).
    Любая попытка «достать значение» приводит к выбросу error
    (кроме unwrap_or, который возвращает запасное значение).
    """
    def __init__(self, error: Exception):
        # Сохраняем исключение, возникшее на шаге.
        self.error = error

    def is_ok(self) -> bool:
        # Для Err всегда False.
        return False

    def unwrap(self) -> T:
        # Поведение Err: при попытке распаковки бросаем исходное исключение.
        raise self.error

    def unwrap_or(self, default: T) -> T:
        # Возвращаем запасное значение для «ошибочного» результата.
        return default

    def unwrap_or_raise(self) -> T:
        # Явно пробрасываем исходную ошибку.
        raise self.error

    def __repr__(self):
        # Короткое представление с типом/сообщением исключения.
        return f"Err({self.error!r})"


# --- Шаг пайплайна: поддерживает value | step ---
class Step(Generic[T, U]):
    """
    Обёртка над функцией одного шага пайплайна.
    Поддерживает синтаксис: значение | step(fn) | step(fn2) | ...
    Правило:
      - если слева Ok(x) или «сырая» T — применяем функцию к x и упаковываем в Ok;
      - если слева Err(e) — не вызываем функцию и проталкиваем ошибку дальше («коротим»).
    """
    def __init__(self, fn: Callable[[T], Union[U, Result[U]]]):
        """
        :param fn: функция шага, принимает T и возвращает:
                   - U (обычное значение) — будет автоматически обёрнуто в Ok;
                   - или Result[U] (Ok/Err) — будет передано как есть.
        """
        self.fn = fn

    def __ror__(self, left: Union[T, Result[T]]) -> Result[U]:
        """
        Реализация оператора «правого» OR (value | step):
        интерфейс Python вызывает step.__ror__(value).

        :param left: левый операнд — либо «сырой» T, либо Result[T] (Ok/Err).
        :return: Result[U] — Ok при успехе, Err при ошибке.
        Логика:
          1) Если слева уже Err — возвращаем Err как есть (short-circuit).
          2) Иначе извлекаем значение (для Ok) или берём T напрямую.
          3) Вызываем fn(value).
             - если fn вернула U — заворачиваем в Ok(U);
             - если fn вернула Result[U] — возвращаем как есть;
             - если fn выбросила исключение — превращаем в Err(exception).
        """
        # 1) короткое замыкание: если слева Err — просто проталкиваем дальше
        if isinstance(left, Err):
            # type: ignore[return-value] — mypy/pyright могут не вывести совместимость,
            # но по факту Err[T] совместим с Result[U] в рамках проталкивания.
            return left  # type: ignore[return-value]

        # 2) извлекаем «сырое» значение:
        #    - если слева Ok(x) — берём x через unwrap();
        #    - если слева сырой T — берём как есть.
        value = left.unwrap() if isinstance(left, Ok) else left
        try:
            # 3) выполняем функцию шага
            out = self.fn(value)  # тип: U | Result[U]

            # Если функция сама вернула Result — передаём дальше как есть.
            # Иначе оборачиваем «сырое» значение в Ok.
            return out if isinstance(out, (Ok, Err)) else Ok(out)
        except Exception as e:
            # Любую ошибку шага переводим в Err, чтобы пайплайн продолжил
            # проталкивать её дальше без вызова последующих шагов.
            return Err(e)


# --- Утилиты для удобства построения пайплайна ---
def step(fn: Callable[[T], Union[U, Result[U]]]) -> Step[T, U]:
    """
    Хелпер: превращает произвольную функцию шага в Step,
    чтобы её можно было подключать через оператор |.
    """
    return Step(fn)


def tap(fn: Callable[[T], None]) -> Step[T, T]:
    """
    Хелпер: «подглядывающий» шаг, который ничего не меняет,
    но выполняет побочный эффект (логирование, метрика, трейсинг).
    Возвращает исходное значение T, чтобы цепочка не прерывалась.
    """
    def _inner(x: T) -> T:
        fn(x)     # побочное действие
        return x  # пропускаем значение дальше без изменений
    return Step(_inner)


# --- Домен той же задачи ---
@dataclass(frozen=True)
class OrderInput:
    user_id: int
    items: list[dict]
    coupon: str | None = None

@dataclass
class Order:
    user_id: int
    items: list[dict]
    coupon: str | None
    total: float

# --- Шаги (функции). Исключения автоматически превратятся в Err ---
def validate(data: OrderInput) -> OrderInput:
    if data.user_id <= 0 or not data.items:
        raise ValueError("invalid payload")
    return data

def antifraud(data: OrderInput) -> OrderInput:
    if len(data.items) > 50:
        raise PermissionError("fraud detected")
    return data

def normalize_items(data: OrderInput) -> OrderInput:
    norm = [dict(sku=i["sku"], qty=int(i["qty"]), price=float(i["price"])) for i in data.items]
    return replace(data, items=norm)

def discount_and_total(data: OrderInput) -> Order:
    total = sum(i["qty"] * i["price"] for i in data.items)
    if data.coupon == "WELCOME10":
        total *= 0.9
    elif data.coupon == "VIP20" and data.user_id in (1, 2, 3):
        total *= 0.8
    return Order(user_id=data.user_id, items=data.items, coupon=data.coupon, total=round(total, 2))

if __name__ == "__main__":
    payload = OrderInput(
        user_id=10,
        items=[
            {"sku": "X", "qty": 2, "price": 100.0},
            {"sku": "X", "qty": 2, "price": 100.0},
            {"sku": "X", "qty": 2, "price": 100.0}],
        coupon="WELCOME10",
    )

    result: Result[Order] = (
        payload
        | step(validate)
        | tap(lambda d: print(f"[tap] items={len(d.items)}"))
        | step(antifraud)
        | step(normalize_items)
        | step(discount_and_total)  # финальный шаг вернёт Order
    )

    if result.is_ok():
        order = result.unwrap()
        print(f"[log] user={order.user_id} total={order.total:.2f}")
        print(order)
    else:
        print("ERROR:", result)  # Err(ValueError('...')) и т.д.
