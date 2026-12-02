from __future__ import annotations

import inspect
from dataclasses import dataclass
from typing import Any, get_type_hints

from lifetime import Lifetime
from scope import Scope


@dataclass
class _Registration:
    implementation: type
    lifetime: Lifetime
    singleton_instance: object | None = None


class Container:
    """Регистрирует зависимости, создаёт их и внедряет через конструктор."""

    def __init__(self) -> None:
        self._registrations: dict[type, _Registration] = {}

    def register(
        self,
        service: type,
        implementation: type | None = None,
        lifetime: Lifetime = Lifetime.TRANSIENT,
    ) -> None:
        """Зарегистрировать класс или связать абстракцию с реализацией."""
        implementation = implementation or service

        if not isinstance(lifetime, Lifetime):
            raise TypeError("lifetime должен быть одним из значений Lifetime.")
        if not inspect.isclass(service) or not inspect.isclass(implementation):
            raise TypeError("Для регистрации необходимо передать классы.")
        if not issubclass(implementation, service):
            raise TypeError(
                f"{implementation.__name__} должен реализовывать "
                f"{service.__name__}."
            )
        if service in self._registrations:
            raise ValueError(f"Зависимость {service.__name__} уже зарегистрирована.")

        self._registrations[service] = _Registration(implementation, lifetime)

    def create_scope(self) -> Scope:
        """Создать новую область жизни Scoped-зависимостей."""
        return Scope(self)

    def resolve(self, service: type) -> Any:
        """Получить зависимость, не создавая Scope."""
        return self._resolve(service, scope=None, stack=())

    def _resolve(self, service: type, scope: Scope | None, stack: tuple[type, ...]) -> Any:
        if service in stack:
            chain = " -> ".join(item.__name__ for item in (*stack, service))
            raise RuntimeError(f"Обнаружена циклическая зависимость: {chain}.")

        registration = self._registrations.get(service)
        if registration is None:
            raise KeyError(f"Зависимость {service.__name__} не зарегистрирована.")

        next_stack = (*stack, service)

        if registration.lifetime is Lifetime.SINGLETON:
            if registration.singleton_instance is None:
                registration.singleton_instance = self._create(
                    registration.implementation, scope=None, stack=next_stack
                )
            return registration.singleton_instance

        if registration.lifetime is Lifetime.SCOPED:
            if scope is None:
                raise RuntimeError(
                    f"Для Scoped-зависимости {service.__name__} нужен активный Scope."
                )
            return scope._get_or_create(
                service,
                lambda: self._create(registration.implementation, scope, next_stack),
            )

        return self._create(registration.implementation, scope, next_stack)

    def _create(self, implementation: type, scope: Scope | None, stack: tuple[type, ...]) -> Any:
        constructor = implementation.__init__
        signature = inspect.signature(constructor)
        hints = get_type_hints(constructor)
        dependencies: dict[str, object] = {}

        parameters = list(signature.parameters.values())
        for parameter in parameters:
            if parameter.name == "self":
                continue
            if parameter.kind in (
                inspect.Parameter.VAR_POSITIONAL,
                inspect.Parameter.VAR_KEYWORD,
            ):
                continue

            dependency_type = hints.get(parameter.name)
            if dependency_type is None:
                if parameter.default is not inspect.Parameter.empty:
                    continue
                raise TypeError(
                    f"У параметра {parameter.name} класса "
                    f"{implementation.__name__} отсутствует аннотация типа."
                )
            if not inspect.isclass(dependency_type):
                raise TypeError(
                    f"Параметр {parameter.name} класса {implementation.__name__} "
                    "должен иметь аннотацию конкретного класса."
                )
            dependencies[parameter.name] = self._resolve(dependency_type, scope, stack)

        return implementation(**dependencies)
