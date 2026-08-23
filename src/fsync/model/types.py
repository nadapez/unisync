from pyclbr import Class
from re import A
from typing import NewType
from pathlib import Path, PosixPath
    

class AbsolutePath(Path):
    def __new__(cls, *args, **kwargs):
        return super().__new__(cls, *args, **kwargs).resolve()

class RelativePath(Path):
    def __new__(cls, *args, **kwargs):
        assert not Path(*args, **kwargs).is_absolute(), "RelativePath must be relative"
        return super().__new__(cls, *args, **kwargs)



class MountPoint(AbsolutePath):
    pass

class MappedPath(RelativePath):
    pass

class AnchorPath(RelativePath):
    pass

class TailPath(RelativePath):
    pass

