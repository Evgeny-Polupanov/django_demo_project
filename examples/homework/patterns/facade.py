class Dresscode:
    def pass_dresscode(self, clothing: str) -> bool:
        if clothing not in ("suit", "dress"):
            raise ValueError("Only suits and dresses are allowed in this nightclub")
        print("Dresscode passed")
        return True

class TicketCheck:
    def check(self, ticket_code: str) -> bool:
        ticket_codes = ["123", "456", "789"]
        if ticket_code not in ticket_codes:
            raise ValueError("Invalid ticket")
        print("Ticket is valid")
        return True

class Wardrobe:
    def check(self, jacket_size: int) -> bool:
        if jacket_size not in range(1, 8):
            raise ValueError("We can't fit your jacket on a hanger in the wardrobe")
        print("Wardrobe passed")
        return True


class NightclubFacade:
    def __init__(self, dresscode: Dresscode, ticket_check: TicketCheck, wardrobe: Wardrobe):
        self.dresscode = dresscode
        self.ticket_check = ticket_check
        self.wardrobe = wardrobe

    def check_attendee(self, clothing: str, ticket_code: str, jacket_size: int) -> dict:
        try:
            self.dresscode.pass_dresscode(clothing)
            self.ticket_check.check(ticket_code)
            self.wardrobe.check(jacket_size)
        except Exception as e:
            print(e)

        print("You're in!")

        return {"success": True}


class NightclubController:
    def __init__(self, facade: NightclubFacade):
        self.facade = facade

    def check_attendee(self, clothing: str, ticket_code: str, jacket_size: int) -> dict:
        return self.facade.check_attendee(clothing, ticket_code, jacket_size)


if __name__ == "__main__":
    facade = NightclubFacade(Dresscode(), TicketCheck(), Wardrobe())
    ctrl = NightclubController(facade)
    ctrl.check_attendee("suit", "456", 4)
