from abc import ABC, abstractmethod


class Notification(ABC):
    @abstractmethod
    def send_notification(self):
        pass


class SMSNotification(Notification):
    def send_notification(self):
        print("An SMS has been sent.")


class EmailNotification(Notification):
    def send_notification(self):
        print("An email has been sent.")


class PushNotification(Notification):
    def send_notification(self):
        print("A push notification has been sent.")


class NotificationService(ABC):
    def notify(self) -> None:
        notification = self.create_notification()
        notification.send_notification()

    @abstractmethod
    def create_notification(self) -> Notification:
        pass


class SMSNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return SMSNotification()


class EmailNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return EmailNotification()


class PushNotificationService(NotificationService):
    def create_notification(self) -> Notification:
        return PushNotification()


sms_notification_service = SMSNotificationService()
email_notification_service = EmailNotificationService()
push_notification_service = PushNotificationService()

sms_notification_service.notify()
email_notification_service.notify()
push_notification_service.notify()
