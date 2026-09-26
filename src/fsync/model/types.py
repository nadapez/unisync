from pathlib import PosixPath as Path

_BasePath = type(Path())
    

class AbsolutePath(_BasePath):
    def __init__(self, p, **kwargs):
        p = Path(p)
        if not p.is_absolute():
            p = p.resolve()
        super().__init__(p, **kwargs)

class RelativePath(Path):
    pass

class MountPoint(AbsolutePath):
    pass

class MappedPath(RelativePath):
    pass

class AnchorPath(RelativePath):
    pass

class TailPath(RelativePath):
    pass

type Namespace = str
