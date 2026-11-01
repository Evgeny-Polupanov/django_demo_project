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


class OnBoardingError(RuntimeError):
    pass


class OnBoardingFacade:
    def __init__(self, repo: UserRepo, mailer: Mailer, billing: Billing, analytics: Analytics):
        self.repo = repo
        self.mailer = mailer
        self.billing = billing
        self.analytics = analytics

    def register_user(self, email: str, name: str) -> dict:
        user = self.repo.create(email, name)

        try:
            self.mailer.send_welcome(user["email"])
        except Exception as e:
            print("[WARNING] email failed", e)

        try:
            self.billing.assign_trial(user["id"], plan="trial")
        except Exception as e:
            raise OnBoardingError(f"Billing failed for user {user["id"]}") from e

        self.analytics.track("User registered", {"user_id": user["id"], "email": user["email"]})
        return user


class OnBoardingController:
    def __init__(self, facade: OnBoardingFacade):
        self.facade = facade

    def register(self, email: str, name: str) -> dict:
        return self.facade.register_user(email, name)


if __name__ == "__main__":
    facade = OnBoardingFacade(UserRepo(), Mailer(), Billing(), Analytics())
    ctrl = OnBoardingController(facade)
    ctrl.register("alice@example.com", "Alice")
