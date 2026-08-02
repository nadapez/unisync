from typing import NewType
from pathlib import Path, PosixPath
    

class AbsolutePath(Path):
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, *args, **kwargs).resolve()

class RelativePath(Path):
    def __new__(cls, *args, **kwargs):
        assert not Path(*args, **kwargs).is_absolute(), "RelativePath must be relative"
        return super().__new__(cls, *args, **kwargs)

MountPoint = NewType("MountPoint", AbsolutePath)
MappedPath = NewType("MappedPath", AbsolutePath)
AnchorPath = NewType("AnchorPath", RelativePath)
TailPath = NewType("TailPath", RelativePath)
