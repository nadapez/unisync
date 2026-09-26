from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias
from os import PathLike

from .types import TailPath, AbsolutePath, RelativePath, AnchorPath, Namespace
PathInput: TypeAlias = str | PathLike[str]


@dataclass(frozen=True, slots=True)
class LocatedPath:
    location: Location
    namespace: Namespace
    tail_path: TailPath

    @property
    def absolute_path(self) -> AbsolutePath:
        return self.namespace_path / self.tail_path

    @property
    def sync_absolute_path(self) -> AbsolutePath:
        return self.sync_namespace_path / self.tail_path

    @property
    def sync_namespace_path(self) -> AbsolutePath:
        return self.location.get_sync_namespace_path(self.namespace)

    @property
    def namespace_path(self) -> AbsolutePath:
        return self.location.get_namespace_path(self.namespace)


@dataclass(frozen=True, slots=True)
class Location:
    name: str
    mount_point: AbsolutePath
    remote_path: AbsolutePath | None
    sync_folder: RelativePath
    namespace: str | None

    def __post_init__(self):
        pass

    @property
    def sync_folder_absolute(self) -> AbsolutePath:
        return self.mount_point / self.sync_folder

    def get_anchor(self, namespace: str) -> AnchorPath:
        if namespace == self.namespace:
            return AnchorPath()
        return AnchorPath(self.sync_folder / namespace)

    def get_sync_namespace_path(self, namespace: str) -> AbsolutePath:
        if self.remote_path:
            return self.remote_path / self.get_anchor(namespace)
        return self.get_namespace_path(namespace)

    def get_namespace_path(self, namespace: str) -> AbsolutePath:
        return self.mount_point / self.get_anchor(namespace)

    def find_namespace(self, path: PathInput) -> tuple[str, AbsolutePath]:
        path = Path(path)

        if path.is_relative_to(self.sync_folder_absolute):
            name = path.relative_to(self.sync_folder_absolute).parts[0]
            return name, self.sync_folder_absolute / name
        else:
            if self.namespace is not None:
                return self.namespace, self.mount_point
        raise ValueError(
            f"Path {path} does not belong to any namespace in location {self.name}"
        )

    def parse_local_path(self, path: PathInput) -> LocatedPath:
        path = Path(path)
        namespace, namespace_path = self.find_namespace(path)

        return LocatedPath(
            location=self,
            namespace=namespace,
            tail_path=TailPath(path.relative_to(namespace_path))
        )
