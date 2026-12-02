from abc import ABC, abstractmethod
from uuid import uuid4


class AppLogger:
    """Журнал приложения. В демонстрации используется как Singleton."""

    def __init__(self) -> None:
        self.instance_id = str(uuid4())
        self._messages: list[str] = []

    def log(self, message: str) -> None:
        self._messages.append(message)

    @property
    def messages(self) -> tuple[str, ...]:
        return tuple(self._messages)


class RequestContext:
    """Данные текущего HTTP-запроса. Используется как Scoped."""

    def __init__(self) -> None:
        self.request_id = str(uuid4())


class NotificationSender(ABC):
    """Общий интерфейс для разных способов отправки уведомлений."""

    @abstractmethod
    def send(self, message: str) -> str:
        raise NotImplementedError


class EmailSender(NotificationSender):
    def __init__(self) -> None:
        self.instance_id = str(uuid4())

    def send(self, message: str) -> str:
        return f"Email отправлен: {message}"


class SmsSender(NotificationSender):
    def __init__(self) -> None:
        self.instance_id = str(uuid4())

    def send(self, message: str) -> str:
        return f"SMS отправлено: {message}"


class NotificationService:
    """Сервис зависит от абстракции отправителя, а не от конкретного класса."""

    def __init__(
        self,
        sender: NotificationSender,
        logger: AppLogger,
        context: RequestContext,
    ) -> None:
        self.sender = sender
        self.logger = logger
        self.context = context

    def notify(self, message: str) -> str:
        result = self.sender.send(message)
        self.logger.log(f"Запрос {self.context.request_id}: {result}")
        return result
