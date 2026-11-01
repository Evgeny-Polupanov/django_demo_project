from typing import Protocol


class Worker(Protocol):
    def work(self): ...
    def eat(self): ...
    def sleep(self): ...

class Robot:
    def work(self): ...
    def eat(self):
        raise NotImplementedError
    def sleep(self):
        raise NotImplementedError
