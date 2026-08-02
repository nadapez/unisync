from typing import Collection, List, Tuple
from collections.abc import Mapping
from fsync.location import LocatedPath, Location
from fsync.namespace import Namespace
from fsync.types import AbsolutePath, AnchorPath, RelativePath, TailPath, Path
from fsync.route import Route


class SyncModel:
    def __init__(
        self,
        locations: Collection[Location],
        namespaces: Collection[Namespace],
    ):
        self.locations = {}
        self.namespaces = {}

    def parse_path(self, path: AbsolutePath) -> LocatedPath:
        location = self.get_location_from_path(path)
        return location.parse_local_path(path)

    def get_location_from_path(self, path: AbsolutePath) -> Location:
        for location in self.locations.values():
            if path.is_relative_to(location.mount_point):
                return location
        raise ValueError(f"Path {path} does not belong to any known location")

    def get_location_by_name(self, name: str) -> Location:
        return self.locations[name]

    def add_location(
        self,
        name: str,
        mount_point: AbsolutePath | str,
        remote_path: AbsolutePath|str|None=None,
        namespaces_folder: AbsolutePath|str = AbsolutePath("Sync"),
        namespace_anchors: dict[Namespace, AnchorPath]|None=None,
        is_local: bool = True,
        allow_root: bool = True,
    ):

        if namespace_anchors is None:
            namespace_anchors = {}
        if allow_root and not "" in namespace_anchors.values():
            namespace_anchors[Namespace(name="")] = AnchorPath(RelativePath(""))
        location = Location(
            name=name,
            mount_point=AbsolutePath(mount_point),
            remote_path=AbsolutePath(remote_path) if remote_path else None,
            namespaces_folder=AbsolutePath(namespaces_folder),
            namespace_anchors=namespace_anchors or {},
            is_local=is_local,
            allow_root=allow_root,
        )

        if location.name in self.locations:
            raise ValueError(f"Location with name {location.name} already exists")
        self.locations[location.name] = location
