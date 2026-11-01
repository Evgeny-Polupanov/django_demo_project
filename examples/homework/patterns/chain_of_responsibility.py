from dataclasses import dataclass
from typing import Protocol


@dataclass
class Mushroom:
    name: str
    is_poisonous: bool
    is_narcotic: bool
    size: int
    count: int


class Handler(Protocol):
    def set_next(self, nxt: "Handler") -> "Handler":
        pass

    def handle(self, data: Mushroom) -> Mushroom:
        pass


class BaseHandler:
    def __init__(self):
        self._next: Handler | None = None

    def set_next(self, nxt: Handler) -> Handler:
        self._next = nxt
        return nxt

    def next(self, data: Mushroom) -> Mushroom:
        if self._next is None:
            return data
        return self._next.handle(data)


class IsMushroom(BaseHandler):
    def handle(self, data: Mushroom) -> Mushroom:
        if "berry" in data.name:
            raise ValueError("It's not what we're looking for")
        print("Mushroom indeed")
        return self.next(data)


class IsEdible(BaseHandler):
    def handle(self, data: Mushroom) -> Mushroom:
        if data.is_poisonous:
            raise ValueError("It's gonna kill you")
        print("Looks yummy")
        return self.next(data)


class IsLegal(BaseHandler):
    def handle(self, data: Mushroom) -> Mushroom:
        if data.is_narcotic:
            raise ValueError("You're gonna get arrested")
        print("I'm clean")
        return self.next(data)


class IsFit(BaseHandler):
    def handle(self, data: Mushroom) -> Mushroom:
        bag_limit = 50
        mushrooms_amount = data.size * data.count
        if mushrooms_amount > bag_limit:
            raise ValueError("It's not gonna fit in your bag")
        print("I'm good to go")
        return data


def build_pipeline() -> Handler:
    head = IsMushroom()
    head.set_next(IsEdible())\
    .set_next(IsLegal())\
    .set_next(IsFit())
    return head

def get_mushroom(payload: dict) -> Mushroom:
    data = Mushroom(
        name=payload["name"],
        is_poisonous=payload["is_poisonous"],
        is_narcotic=payload["is_narcotic"],
        size=payload["size"],
        count=payload["count"],
    )
    result = build_pipeline().handle(data)
    assert isinstance(result, Mushroom)
    print("Success")
    return result

if __name__ == "__main__":
    mushroom = get_mushroom(payload={
        "name": "Button Mushroom",
        "is_poisonous": False,
        "is_narcotic": False,
        "size": 5,
        "count": 2,
    })
    print(mushroom)
