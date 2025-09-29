# Вводим фасад OnboardingFacade, который инкапсулирует сценарий.

class UserRepo:
    def create(self, email: str, name: str) -> dict:
        print("[DB] INSERT user")
        return {"id": 101, "email": email, "name": name}

class Mailer:
    def send_welcome(self, to: str) -> None:
        print(f"[MAIL] Welcome -> {to}")

class Billing:
    def assign_trial(self, user_id: int, plan: str = "trial") -> None:
        print(f"[BILLING] plan={plan} to user_id={user_id}")

class Analytics:
    def track(self, event: str, payload: dict) -> None:
        print(f"[ANALYTICS] {event}: {payload}")

class OnboardingError(RuntimeError):
    pass

class OnboardingFacade:
    """Фасад: одна точка входа для онбординга. Координирует подсистемы и
    прячет детали (порядок вызовов, обработку ошибок, ретраи/компенсации)."""

    def __init__(self, repo: UserRepo, mailer: Mailer, billing: Billing, analytics: Analytics):
        self.repo = repo
        self.mailer = mailer
        self.billing = billing
        self.analytics = analytics

    def register_user(self, email: str, name: str) -> dict:
        user = self.repo.create(email, name)

        # правила/порядок спрятаны внутри фасада
        try:
            self.mailer.send_welcome(user["email"])
        except Exception as e:
            # централизованный хендлинг (лог/метрика/алерт)
            print("[WARN] mail failed:", e)

        try:
            self.billing.assign_trial(user["id"], plan="trial")
        except Exception as e:
            # можно компенсировать/эскалировать
            raise OnboardingError(f"billing failed for user {user['id']}") from e

        # события пишем один раз здесь
        self.analytics.track("user_registered", {"user_id": user["id"], "email": user["email"]})
        return user

# Клиентский код теперь простой и устойчивый
class OnboardingController:
    def __init__(self, facade: OnboardingFacade):
        self.facade = facade

    def register(self, email: str, name: str) -> dict:
        return self.facade.register_user(email, name)

# --- Демонстрация ---
if __name__ == "__main__":
    facade = OnboardingFacade(UserRepo(), Mailer(), Billing(), Analytics())
    ctrl = OnboardingController(facade)
    ctrl.register("alice@example.com", "Alice")
