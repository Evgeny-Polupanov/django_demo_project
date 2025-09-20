class StripePayment:

    def pay(self):
        print('pay')

class OrderService:
    def __init__(self):
        self.payment = StripePayment()   # жёсткая привязка

    def checkout(self, order):
        self.payment.pay(order.total)
