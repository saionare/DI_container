from enum import Enum


class Lifetime(Enum):
    """Три режима времени жизни зависимостей."""

    SINGLETON = "singleton"
    SCOPED = "scoped"
    TRANSIENT = "transient"
