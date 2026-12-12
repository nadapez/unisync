from dataclasses import dataclass

from .location import Location


@dataclass(frozen=True, slots=True)
class Route:
    source: Location
    target: Location
    namespace: str

    @property
    def source_path(self):
        return self.source.get_namespace_path(self.namespace)

    @property
    def target_path(self):
        return self.target.get_namespace_path(self.namespace)
