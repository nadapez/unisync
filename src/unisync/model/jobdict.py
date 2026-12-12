from .route import Route
from .types import TailPath


class JobDict(dict[Route, list[TailPath]]):
    def add(self, route: Route, tail: TailPath):
        self.setdefault(route, []).append(tail)
