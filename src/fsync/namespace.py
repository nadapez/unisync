from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Namespace:
    name: str
    namespaces: ClassVar[dict[str, Namespace]] = {}

    def __post_init__(self):
        if self.name in self.namespaces:
            raise ValueError(f"Namespace with name {self.name} already exists")
        self.namespaces[self.name] = self

    @classmethod
    def get_namespace_by_name(cls, name):
        return cls.namespaces.get(name)

    @classmethod
    def get_namespace_by_name_or_create(cls, name):
        assert isinstance(name, str)
        return cls.get_namespace_by_name(name) or cls(name)
