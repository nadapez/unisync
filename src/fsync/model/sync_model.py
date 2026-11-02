from typing import Collection
from .location import LocatedPath, Location
from .types import AbsolutePath, RelativePath
from .route import Route


class SyncModel:
    def __init__(self):
        self.locations: dict[str,Location] = {}

    def locate_path(self, path: AbsolutePath) -> LocatedPath:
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
        remote_path: AbsolutePath | str | None = None,
        sync_folder: RelativePath | str = RelativePath("Sync"),
        namespace: str | None = None,
        allow_root: bool = True,
    ):
        if name in self.locations:
            raise ValueError(f"Location with name {name} already exists")

        location = Location(
            name=name,
            mount_point=AbsolutePath(mount_point),
            remote_path=AbsolutePath(remote_path) if remote_path else None,
            sync_folder=RelativePath(sync_folder),
            namespace=namespace,
        )

        self.locations[location.name] = location
