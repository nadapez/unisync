from pathlib import PosixPath as Path

_BasePath = type(Path())
    

class AbsolutePath(_BasePath):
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

type Namespace = str
