from dataclasses import dataclass, field, InitVar
from pathlib import Path
from typing import ClassVar, TypeAlias
from os import PathLike

from .namespace import Namespace

PathInput: TypeAlias = str | PathLike[str]


@dataclass
class ParsedPath:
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
    mount_point_i: InitVar[PathInput]

    remote_path_i: InitVar[PathInput | None] = None
    namespaces_folder_i: InitVar[PathInput] = "Sync"
    namespace_anchors_i: InitVar[dict[Namespace, PathInput] | None] = None
    namespace_for_root_i: InitVar[str | Namespace | None] = None

    mount_point: Path = field(init=False)
    remote_path: Path | None = field(init=False)
    namespaces_folder: Path = field(init=False)
    namespace_anchors: dict[Namespace, Path] = field(init=False)

    is_local: bool = True
    allow_root: bool = True

    locations: ClassVar[dict[str, Location]] = {}

    def __post_init__(
        self,
        mount_point_i,
        remote_path_i,
        namespaces_folder_i,
        namespace_anchors_i,
        namespace_for_root_i,
    ):
        self.mount_point = Path(mount_point_i)
        if remote_path_i is not None:
            self.remote_path = Path(remote_path_i)
        else:
            self.remote_path = None

        self.namespaces_folder = Path(namespaces_folder_i)

        self.namespace_anchors = (
            {k: Path(v) for k, v in namespace_anchors_i.items()}
            if namespace_anchors_i
            else {}
        )

        if len(self.namespace_anchors) > len(set(self.namespace_anchors.values())):
            raise ValueError("Duplicate anchors in namespace_anchors")
        
        if self.allow_root and Path("") not in self.namespace_anchors.values():
            # get namespace for root
            if not namespace_for_root_i:
                namespace_for_root_i = self.name
            if isinstance(namespace_for_root_i, str):
                namespace_for_root = Namespace.get_namespace_by_name_or_create(
                    namespace_for_root_i
                )
            else:
                namespace_for_root = namespace_for_root_i

            if namespace_for_root not in self.namespace_anchors:
                self.namespace_anchors[namespace_for_root] = Path("")

        self.namespace_anchors = dict(
            sorted(
                self.namespace_anchors.items(),
                key=lambda x: len(x[1].parts),
                reverse=True,
            )
        )

        self.locations[self.name] = self

    @property
    def namespaces_folder_absolute(self) -> Path:
        return self.mount_point / self.namespaces_folder

    @classmethod
    def get_location_from_path(cls, path: Path | str) -> Location:
        path = Path(path)

        for location in sorted(
                cls.locations.values(),
                key=lambda l: len(l.mount_point.parts),
                reverse=True):
            if path.is_relative_to(location.mount_point):
                return location

        raise ValueError(f"Path {path} does not belong to any location")

    @classmethod
    def get_location_by_name(cls, name: str) -> Location:
        return cls.locations[name]

    def get_anchor(self, namespace: Namespace) -> Path:
        anchor = self.namespace_anchors.get(namespace)
        if anchor is None:
            anchor = self.namespaces_folder / namespace.name
        return anchor
    
    def get_sync_namespace_path(self, namespace: Namespace) -> Path:
        if self.remote_path:
            return self.remote_path / self.get_anchor(namespace)
        return self.get_namespace_path(namespace)

    def get_namespace_path(self, namespace: Namespace) -> Path:
        return self.mount_point / self.get_anchor(namespace)

    @classmethod
    def parse_path(cls, path: PathInput) -> ParsedPath:
        path = Path(path)
        location = cls.get_location_from_path(path)
        return location.parse_local_path(path)

    def find_namespace(self, path: PathInput) -> tuple[Namespace, Path]:
        path = Path(path)

        if path.is_relative_to(self.namespaces_folder_absolute):
            name = path.relative_to(self.namespaces_folder_absolute).parts[0]
            if namespace := Namespace.get_namespace_by_name(name):
                return namespace, self.namespaces_folder_absolute / name
        else:
            for namespace, anchor in self.namespace_anchors.items():
                if path.is_relative_to(self.mount_point / anchor):
                    return namespace, self.mount_point / anchor

        raise ValueError(f"Path {path} does not belong to any namespace in location {self.name}")
    
    def parse_local_path(self, path: PathInput) -> ParsedPath:
        path = Path(path)
        namespace, namespace_path = self.find_namespace(path)

        return ParsedPath(
            location=self,
            namespace=namespace,
            relative_path=path.relative_to(namespace_path),
        )
