
"""
Решаем либо стратегией, либо репозиторием
"""

def get_discount(user_type, price):
    if user_type == "regular":
        return price * 0.9
    if user_type == "vip":
        return price * 0.8
    if user_type == "student":
        return price * 0.85
