from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from container import Container


class Scope:
    """Область, в которой повторно используются Scoped-экземпляры."""

    def __init__(self, container: Container) -> None:
        self._container = container
        self._instances: dict[type, object] = {}
        self._closed = False

    def resolve(self, service: type) -> Any:
        """Получить зависимость в рамках этой области."""
        self._ensure_open()
        return self._container._resolve(service, scope=self, stack=())

    def _get_or_create(self, service: type, factory: Callable[[], object]) -> object:
        self._ensure_open()
        if service not in self._instances:
            self._instances[service] = factory()
        return self._instances[service]

    def _ensure_open(self) -> None:
        if self._closed:
            raise RuntimeError("Нельзя использовать закрытую область Scope.")

    def close(self) -> None:
        """Очистить Scoped-экземпляры и закрыть область."""
        if not self._closed:
            self._instances.clear()
            self._closed = True

    def __enter__(self) -> Scope:
        self._ensure_open()
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        self.close()
