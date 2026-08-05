from dataclasses import dataclass, field, InitVar
from pathlib import Path
from typing import ClassVar, TypeAlias
from os import PathLike
from collections.abc import Mapping

from .namespace import Namespace

PathInput: TypeAlias = str | PathLike[str]


@dataclass
class LocatedPath:
    location: Location
    namespace: Namespace
    relative_path: Path

    @property
    def absolute_path(self) -> Path:
        return self.namespace_path / self.relative_path

    @property
    def sync_absolute_path(self) -> Path:
        return self.sync_namespace_path / self.relative_path

    @property
    def sync_namespace_path(self) -> Path:
        return self.location.get_sync_namespace_path(self.namespace)

    @property
    def namespace_path(self) -> Path:
        return self.location.get_namespace_path(self.namespace)


@dataclass
class Location:
    name: str
    mount_point: Path
    remote_path: Path | None
    sync_folder: Path
    namespace_anchor_map: Mapping[Namespace, Path]

    allow_root: bool = True

    def __post_init__(self):

        if len(self.namespace_anchor_map) > len(set(self.namespace_anchor_map.values())):
            raise ValueError("Duplicate anchors in namespace_anchors")
        
        self.namespace_anchor_map = dict(
            sorted(
                self.namespace_anchor_map.items(),
                key=lambda x: len(x[1].parts),
                reverse=True,
            )
        )


    @property
    def namespaces_folder_absolute(self) -> Path:
        return self.mount_point / self.sync_folder

    def get_anchor(self, namespace: Namespace) -> Path:
        anchor = self.namespace_anchor_map.get(namespace)
        if anchor is None:
            anchor = self.sync_folder / namespace.name
        return anchor
    
    def get_sync_namespace_path(self, namespace: Namespace) -> Path:
        if self.remote_path:
            return self.remote_path / self.get_anchor(namespace)
        return self.get_namespace_path(namespace)

    def get_namespace_path(self, namespace: Namespace) -> Path:
        return self.mount_point / self.get_anchor(namespace)

    def find_namespace(self, path: PathInput) -> tuple[Namespace, Path]:
        path = Path(path)

        if path.is_relative_to(self.namespaces_folder_absolute):
            name = path.relative_to(self.namespaces_folder_absolute).parts[0]
            if namespace := Namespace.get_namespace_by_name(name):
                return namespace, self.namespaces_folder_absolute / name
        else:
            for namespace, anchor in self.namespace_anchor_map.items():
                if path.is_relative_to(self.mount_point / anchor):
                    return namespace, self.mount_point / anchor

        raise ValueError(f"Path {path} does not belong to any namespace in location {self.name}")
    
    def parse_local_path(self, path: PathInput) -> LocatedPath:
        path = Path(path)
        namespace, namespace_path = self.find_namespace(path)

        return LocatedPath(
            location=self,
            namespace=namespace,
            relative_path=path.relative_to(namespace_path),
        )
