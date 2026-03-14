
# До
class OrderService:
    def create_order(self, user, items):
        order = self.repo.save(Order(user=user, items=items))
        NotificationService.send_order_created(order)
        AnalyticsService.track_order(order)
        return order

# После
class EventPublisher:
    def __init__(self, host="localhost"):
        connection = pika.BlockingConnection(pika.ConnectionParameters(host=host))
        self.channel = connection.channel()
        # создаём exchange (тут fanout, чтобы всем подписчикам пришло)
        self.channel.exchange_declare(exchange="events", exchange_type="fanout")

    def publish(self, event_name, payload: dict):
        message = json.dumps({"event": event_name, "data": payload})
        self.channel.basic_publish(
            exchange="events",
            routing_key="",
            body=message.encode("utf-8"),
        )
        print(f"[x] Published {event_name}")

class OrderService:
    def __init__(self, repo, publisher: EventPublisher):
        self.repo = repo
        self.publisher = publisher

    def create_order(self, user, items):
        order = self.repo.save(Order(user=user, items=items))

        # Публикуем событие в RabbitMQ
        self.publisher.publish("order_created", {
            "order_id": order.id,
            "user_id": user.id,
            "total": order.total,
        })

        return order

# Каждый независимый сервис подписан на сообщения и будет уведомлен вызван при появлении order_created
