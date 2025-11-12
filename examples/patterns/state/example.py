class OrderStatus:
    def __init__(self, order: "Order"):
        self.order = order

    def confirm(self):
        pass

    def pay(self):
        pass


class OrderPending(OrderStatus):
    def confirm(self):
        print("Pending confirm")
        self.order.set_status(OrderCompleted(self.order))

    def pay(self):
        print("Pending payment")


class OrderCompleted(OrderStatus):
    def confirm(self):
        print("Completed confirm")

    def pay(self):
        print("Completed payment")


class Order:
    def __init__(self):
        self._status = OrderPending(self)
        print(id(self))

    def get_status(self):
        return self._status

    def set_status(self, status):
        self._status = status

    def confirm(self):
        self._status.confirm()

    def pay(self):
        self._status.pay()


order = Order()
print(id(order))
order.confirm()
order.confirm()
