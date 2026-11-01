from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Protocol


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

# --- Контракт обработчика ---
class Handler(Protocol):
    def set_next(self, nxt: Handler) -> Handler: ...
    def handle(self, data: OrderInput) -> OrderInput | Order: ...

class BaseHandler:
    def __init__(self):
        self._next: Handler | None = None
    def set_next(self, nxt: Handler) -> Handler:
        self._next = nxt
        return nxt  # позволяет "цепочить" set_next(...)
    def next(self, data: OrderInput) -> OrderInput | Order:
        if self._next is None:
            return data
        return self._next.handle(data)

# --- Конкретные обработчики ---
class Validate(BaseHandler):
    def handle(self, data: OrderInput) -> OrderInput | Order:
        print(self.__class__)
        if data.user_id <= 0 or not data.items:
            raise ValueError("invalid payload")
        # было: return replace(data)  -> цепочка обрывалась
        return self.next(replace(data))  # продолжаем цепь

class AntiFraud(BaseHandler):
    def handle(self, data: OrderInput) -> OrderInput | Order:
        print(self.__class__)
        if len(data.items) > 50:
            raise PermissionError("fraud detected")
        return self.next(data)

class NormalizeItems(BaseHandler):
    def handle(self, data: OrderInput) -> OrderInput | Order:
        print(self.__class__)
        norm = [dict(sku=i["sku"], qty=int(i["qty"]), price=float(i["price"])) for i in data.items]
        return self.next(replace(data, items=norm))

class DiscountAndTotal(BaseHandler):
    def handle(self, data: OrderInput) -> Order:
        print(self.__class__)
        total = sum(i["qty"] * i["price"] for i in data.items)
        c = data.coupon
        if c == "WELCOME10":
            total *= 0.9
        elif c == "VIP20" and data.user_id in (1, 2, 3):
            total *= 0.8
        # терминальный шаг: возвращаем готовый Order
        return Order(user_id=data.user_id, items=data.items, coupon=c, total=round(total, 2))

class Tap(BaseHandler):
    """Побочный шаг: лог/метрика/трассировка — не меняет данные."""
    def __init__(self, fn: Callable[[OrderInput], None]):
        super().__init__()
        self.fn = fn
    def handle(self, data: OrderInput) -> OrderInput | Order:
        print(self.__class__)
        self.fn(data)
        return self.next(data)

# --- Сборка цепочки (важно: "сцепляем" set_next) ---
def build_pipeline() -> Handler:
    head = Validate()
    head.set_next(Tap(lambda d: print(f"[tap] items={len(d.items)}")))\
        .set_next(AntiFraud())\
        .set_next(NormalizeItems())\
        .set_next(DiscountAndTotal())
    return head

# --- Клиентский код использует только "голову" цепочки ---
def create_order(payload: dict) -> Order:
    data = OrderInput(
        user_id=payload["user_id"],
        items=payload["items"],
        coupon=payload.get("coupon"),
    )
    result = build_pipeline().handle(data)
    assert isinstance(result, Order)
    print(f"[log] user={result.user_id} total={result.total:.2f}")
    return result

# --- Демонстрация ---
if __name__ == "__main__":
    order = create_order({
        "user_id": 10,
        "items": [{"sku": "X", "qty": 2, "price": 100.0}],
        "coupon": "WELCOME10",
    })
    print(order)
