from app.os_engine.notification_worker import NotificationWorker


class RecoveryManager:
    def __init__(self):
        self.notification_worker = NotificationWorker()

    def start(self):
        self.notification_worker.start()

    def stop(self):
        self.notification_worker.stop()