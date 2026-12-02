from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from container import Container
from lifetime import Lifetime
from services import (
    AppLogger,
    EmailSender,
    NotificationSender,
    NotificationService,
    RequestContext,
)


def build_container() -> Container:
    """Создать контейнер и зарегистрировать режимы для демонстрации."""
    container = Container()
    container.register(AppLogger, lifetime=Lifetime.SINGLETON)
    container.register(RequestContext, lifetime=Lifetime.SCOPED)
    container.register(NotificationSender, EmailSender, lifetime=Lifetime.TRANSIENT)
    container.register(NotificationService, lifetime=Lifetime.SCOPED)
    return container


container = build_container()
app = FastAPI(
    title="DI Container Demo",
    description=(
        "Сервер для демонстрации DI-контейнера, "
        "режимы: Singleton, Scoped и Transient."
    ),
    version="1.0.0",
)


@app.middleware("http")
async def create_request_scope(request: Request, call_next):
    """Создать отдельный Scope на время обработки каждого HTTP-запроса."""
    scope = container.create_scope()
    request.state.di_scope = scope
    try:
        return await call_next(request)
    finally:
        scope.close()


class NotificationRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500, description="Текст уведомления")


@app.get("/", summary="Информация о сервере")
def home() -> dict[str, str]:
    return {
        "message": "DI Container Demo работает.",
        "documentation": "/docs",
        "demonstration": "/demo",
    }


@app.get("/health", summary="Проверка работоспособности")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/demo", summary="Показать три режима Lifetime")
def demonstrate_lifetimes(request: Request) -> dict[str, object]:
    scope = request.state.di_scope

    # Два запроса одного типа внутри одной области позволяют сравнить экземпляры.
    logger_first = scope.resolve(AppLogger)
    logger_second = scope.resolve(AppLogger)

    context_first = scope.resolve(RequestContext)
    context_second = scope.resolve(RequestContext)

    sender_first = scope.resolve(NotificationSender)
    sender_second = scope.resolve(NotificationSender)

    service_first = scope.resolve(NotificationService)
    service_second = scope.resolve(NotificationService)

    return {
        "singleton": {
            "same_instance_inside_request": logger_first is logger_second,
            "instance_id": logger_first.instance_id,
        },
        "scoped": {
            "same_instance_inside_request": context_first is context_second,
            "request_id": context_first.request_id,
            "service_same_inside_request": service_first is service_second,
        },
        "transient": {
            "different_instances_inside_request": sender_first is not sender_second,
            "first_instance_id": sender_first.instance_id,
            "second_instance_id": sender_second.instance_id,
        },
        "automatic_injection": {
            "logger_injected": service_first.logger is logger_first,
            "request_context_injected": service_first.context is context_first,
            "sender_type": type(service_first.sender).__name__,
        },
        "comparison_hint": (
            "Открой /demo несколько раз: Singleton ID останется прежним, "
            "а request_id Scoped-объекта будет новым для каждого запроса."
        ),
    }


@app.post("/notify", summary="Отправить демонстрационное уведомление")
def notify(payload: NotificationRequest, request: Request) -> dict[str, str]:
    scope = request.state.di_scope
    service = scope.resolve(NotificationService)
    result = service.notify(payload.message)
    return {
        "request_id": service.context.request_id,
        "sender": type(service.sender).__name__,
        "result": result,
    }
