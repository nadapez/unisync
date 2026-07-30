from rich import traceback
traceback.install(show_locals=True)

import subprocess as sp
from dataclasses import dataclass
from pathlib import Path
from collections import defaultdict
from logging import getLogger, basicConfig, INFO, WARNING   
from click import command, option, argument
import click


RSYNC_OPT = "-rvit"

class InvalidSyncPath(Exception):
    pass


@dataclass
class Location:
    path: str
    remote_path: str|None = None
    is_local: bool = True
    target_subpath: str = ""


locations = dict(
    phone = Location(
        path="/mnt/internal",
        remote_path="u0_a586@192.168.0.47:/storage/emulated/0", 
        is_local=False,
        target_subpath="Sync/phone"),
    home = Location("/home/nadapez", target_subpath="Sync/home"),
    lg = Location("/mnt/lg", target_subpath="Sync/lg"),
    d = Location("/d", target_subpath="Sync/d"),
    e = Location("/mnt/e", target_subpath="Sync/e"),
    ext = Location("/mnt/ext", target_subpath="Sync/ext")
)

NOT_ALLOWED_PATHS = ["Sync", "mnt"]


def get_loc_alias_for_path(path: Path) -> str:
    for alias, loc in locations.items():
        if path.is_relative_to(loc.path):
            return alias
    raise ValueError(f"Path {path} does not belong to any location")


def get_loc_alias_for_sync_path(sync_path: Path) -> str:
    for alias, loc in locations.items():
        if sync_path.is_relative_to(loc.target_subpath):
            return alias

    raise InvalidSyncPath()        


def get_jobs(files: list[str], target_loc: Location|None) -> defaultdict[tuple[str, str], list[Path]]:
    jobs = defaultdict(list)

    for f in files:
        file_path_abs = Path(f).resolve()
        source_loc_alias = get_loc_alias_for_path(file_path_abs)
        source_loc = locations[source_loc_alias]
        source_loc_path = Path(source_loc.path)

        if not target_loc:
            try:
                target_alias = get_loc_alias_for_sync_path(file_path_abs.relative_to(source_loc.path))
            except InvalidSyncPath:
                raise InvalidSyncPath(f"Target could not be solved for path {file_path_abs}. Must pass a target option or path inside a valid location subpath.")
            target_loc = locations[target_alias]

            rel_path = file_path_abs.relative_to(Path(source_loc.path) / target_loc.target_subpath)
            source_path = Path(source_loc.remote_path or source_loc_path) / target_loc.target_subpath
            source_local_path = source_loc_path / target_loc.target_subpath
            target_path = Path(target_loc.remote_path or target_loc.path)
        else:
            rel_path = file_path_abs.relative_to(source_loc.path)
            source_path = Path(source_loc.remote_path or source_loc_path)
            source_local_path = source_loc_path
            target_path = Path(target_loc.remote_path or target_loc.path) / source_loc.target_subpath

        if target_loc is source_loc:
            raise InvalidSyncPath("Source and target locations cannot be the same")

        parts = rel_path.parts 

        if not parts or rel_path.parts[0] in NOT_ALLOWED_PATHS:
            print(f'Path {rel_path} is not allowed ({source_loc.path})\n')
            raise InvalidSyncPath('Path is not allowed')
    
        jobs[(source_path.as_posix(), target_path.as_posix())].append(file_path_abs.relative_to(source_local_path))
    return jobs


@click.command()
@option("--dry-run", '-n', is_flag=True)
@option("--verbose", '-v', is_flag=True)
@option("--target_alias", '-t')
@option("--rargs", '-A', default="")
@argument("files", nargs=-1)
def main(target_alias, files, dry_run, verbose, rargs):
    if verbose:
        basicConfig(level=INFO)
    else:
        basicConfig(level=WARNING)

    logger = getLogger(__name__)
    info = logger.info

    if target_alias:
        target_loc: Location|None = locations.get(target_alias)
        if target_loc is None:
            raise ValueError(f"Location {target_alias} not found.\n" 
                            f"Valid locations: {list(locations.keys())}")
    else:
        target_loc = None
    
    info(f"Dry run: {dry_run}")
    info(f"Verbose: {verbose}")
    
    cmd_base = ["rsync", RSYNC_OPT, "--files-from=-", "-essh -p 8022"]
    cmd_base.extend(rargs.split())
    if dry_run:
        cmd_base.append("--dry-run")

    try:
        jobs = get_jobs(files, target_loc)
    except InvalidSyncPath as e:
        print(e)
        return
    
    if not jobs:
        print("No files to sync")
        return
    
    for (source_path, target_path), files in jobs.items():
        cmd = cmd_base.copy()
        
        cmd.append(source_path)
        cmd.append(target_path)

        input_text = "\n".join(str(f) for f in files) + "\n"
        print()
        print(" ".join(cmd), '<<< "')
        print(input_text)
        input('"')
        
        sp.run(cmd, input=input_text, text=True)
        print("---")

if __name__ == "__main__":
    main()


