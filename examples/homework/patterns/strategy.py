from abc import ABC, abstractmethod


class OrderStrategy(ABC):
    @abstractmethod
    def calculate_total(self, price: int):
        pass


class LocalOrderStrategy(OrderStrategy):
    def calculate_total(self, price: int):
        total = price + 10
        print("Local order for $%s in total" % total)


class InterCityStrategy(OrderStrategy):
    def calculate_total(self, price: int):
        total = price + 20
        print("Intercity order for $%s in total" % total)


class OrderCalculator:
    def __init__(self, strategy: OrderStrategy):
        """Initialize a calculator with a strategy."""
        self.strategy = strategy

    def set_strategy(self, strategy: OrderStrategy):
        self.strategy = strategy

    def calculate_total(self, price: int):
        self.strategy.calculate_total(price)

price_of_items = 5

calculator = OrderCalculator(LocalOrderStrategy())
calculator.calculate_total(price_of_items)

calculator.set_strategy(InterCityStrategy())
calculator.calculate_total(price_of_items)
