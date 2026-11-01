from dataclasses import dataclass


@dataclass
class Order:
    user_id: int
    items: list[dict]  # [{"sku":"X", "qty":2, "price":100.0}, ...]
    coupon: str | None = None
    total: float = 0.0
    flagged: bool = False

def create_order(payload: dict) -> Order:
    # 1) базовая валидация
    if "user_id" not in payload or not payload.get("items"):
        raise ValueError("invalid payload")

    # 2) антифрод
    if payload["user_id"] <= 0 or len(payload["items"]) > 50:
        # помечаем и прерываем
        print("[fraud] suspicious order")
        raise PermissionError("fraud detected")

    # 3) расчёт суммы
    total = sum(i["qty"] * i["price"] for i in payload["items"])

    # 4) скидки
    coupon = payload.get("coupon")
    if coupon == "WELCOME10":
        total *= 0.9
    elif coupon == "VIP20" and payload["user_id"] in (1, 2, 3):
        total *= 0.8
    elif coupon:
        print("[coupon] unknown coupon, ignoring")

    # 5) лог + метрики
    print(f"[log] user={payload['user_id']} total={total:.2f}")

    # 6) сборка
    return Order(
        user_id=payload["user_id"],
        items=payload["items"],
        coupon=coupon,
        total=round(total, 2),
    )

# --- Демонстрация ---
if __name__ == "__main__":
    order = create_order({"user_id": 10, "items":[{"sku":"X","qty":2,"price":100.0}], "coupon":"WELCOME10"})
    print(order)
