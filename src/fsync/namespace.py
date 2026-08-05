from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Namespace:
    name: str
