# Хотим создать пользователя и провести онбординг:
# - сохранить в БД
# - выслать приветственное письмо
# - начислить trial-план в биллинге
# - записать событие в аналитику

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

class OnboardingController:  # клиентский код (например, веб-контроллер)
    def __init__(self, repo: UserRepo, mailer: Mailer, billing: Billing, analytics: Analytics):
        self.repo = repo
        self.mailer = mailer
        self.billing = billing
        self.analytics = analytics

    def register(self, email: str, name: str) -> dict:
        # 👇 координация подсистем размазана по контроллеру
        user = self.repo.create(email, name)
        try:
            self.mailer.send_welcome(user["email"])
        except Exception as e:
            # локальная компенсация
            print("[WARN] mail failed:", e)

        self.billing.assign_trial(user["id"], plan="trial")
        self.analytics.track("user_registered", {"user_id": user["id"], "email": user["email"]})
        return user


# --- Демонстрация ---
if __name__ == "__main__":
    ctrl = OnboardingController(UserRepo(), Mailer(), Billing(), Analytics())
    ctrl.register("alice@example.com", "Alice")
