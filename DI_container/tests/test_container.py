import unittest

from container import Container
from lifetime import Lifetime
from services import AppLogger, EmailSender, NotificationSender, RequestContext


class ContainerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.container = Container()
        self.container.register(AppLogger, lifetime=Lifetime.SINGLETON)
        self.container.register(RequestContext, lifetime=Lifetime.SCOPED)
        self.container.register(NotificationSender, EmailSender, lifetime=Lifetime.TRANSIENT)

    def test_singleton_is_shared_between_scopes(self) -> None:
        with self.container.create_scope() as first_scope:
            first = first_scope.resolve(AppLogger)
        with self.container.create_scope() as second_scope:
            second = second_scope.resolve(AppLogger)
        self.assertIs(first, second)

    def test_scoped_is_shared_inside_scope_but_not_between_scopes(self) -> None:
        with self.container.create_scope() as first_scope:
            first_a = first_scope.resolve(RequestContext)
            first_b = first_scope.resolve(RequestContext)
        with self.container.create_scope() as second_scope:
            second = second_scope.resolve(RequestContext)
        self.assertIs(first_a, first_b)
        self.assertIsNot(first_a, second)

    def test_transient_creates_new_instance_each_time(self) -> None:
        with self.container.create_scope() as scope:
            first = scope.resolve(NotificationSender)
            second = scope.resolve(NotificationSender)
        self.assertIsNot(first, second)

    def test_scoped_dependency_requires_scope(self) -> None:
        with self.assertRaises(RuntimeError):
            self.container.resolve(RequestContext)

    def test_closed_scope_cannot_resolve(self) -> None:
        scope = self.container.create_scope()
        scope.close()
        with self.assertRaises(RuntimeError):
            scope.resolve(RequestContext)


if __name__ == "__main__":
    unittest.main()
