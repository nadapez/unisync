from dataclasses import dataclass, field, InitVar
from re import sub

from .location import Location
from .namespace import Namespace


@dataclass(frozen=True, slots=True)
class Route:
    source: Location
    target: Location
    namespace: Namespace

    @property
    def source_path(self):
        return self.source.get_namespace_path(self.namespace)

    @property
    def target_path(self):
        return self.target.get_namespace_path(self.namespace)
