
"""
Решаем либо стратегией, либо репозиторием
"""

def get_discount(user_type, price):
    if user_type == "regular":
        return price * 0.9
    elif user_type == "vip":
        return price * 0.8
    elif user_type == "student":
        return price * 0.85