from rich import traceback

traceback.install(show_locals=True)

import subprocess as sp
from pathlib import Path
from collections import defaultdict
from logging import getLogger, basicConfig, INFO, WARNING

from click import command, option, argument
import click

from .location import Location, ParsedPath, Namespace


RSYNC_OPT = "-rvit"
dat = Namespace("dat")


phone = Location(
    name="phone",
    mount_point_i="/mnt/internal",
    remote_path_i="u0_a586@192.168.0.47:/storage/emulated/0",
    is_local=False,
)

home = Location(
    name="home",
    mount_point_i="/home/nadapez",
)

lg = Location(mount_point_i="/mnt/lg", name="lg", namespace_for_root_i=dat)
d = Location(name="d", mount_point_i="/d", namespace_for_root_i=dat)
e = Location(name="e", mount_point_i="/mnt/e", namespace_for_root_i=dat)
ext = Location(name="ext", mount_point_i="/mnt/ext")


def get_jobs(
    files: list[Path], target_location: Location
) -> defaultdict[tuple[str, str], list[str]]:

    jobs = defaultdict(list)

    for f in files:
        path = Path(f).resolve()
        resolved_path = Location.parse_path(path)
        source_location = resolved_path.location

        if target_location is source_location:
            raise ValueError("Source and target locations cannot be the same")

        jobs[
            (
                resolved_path.sync_namespace_path.as_posix(),
                target_location.get_sync_namespace_path(
                    resolved_path.namespace
                ).as_posix(),
            )
        ].append(resolved_path.relative_path.as_posix())

    return jobs


@click.command()
@option("--dry-run", "-n", is_flag=True)
@option("--verbose", "-v", is_flag=True)
@option("--target_alias", "-t")
@option("--rargs", "-A", default="")
@argument("files", nargs=-1)
def main(target_alias, files, dry_run, verbose, rargs):
    if verbose:
        basicConfig(level=INFO)
    else:
        basicConfig(level=WARNING)

    logger = getLogger(__name__)
    info = logger.info

    if not target_alias:
        raise ValueError("Must pass a target_alias")
    target_loc: Location | None = Location.get_location_by_name(target_alias)
    if target_loc is None:
        raise ValueError(
            f"Location {target_alias} not found.\n"
            f"Valid locations: {list(Location.locations.keys())}"
        )

    info(f"Dry run: {dry_run}")
    info(f"Verbose: {verbose}")

    cmd_base = ["rsync", RSYNC_OPT, "--files-from=-", "-essh -p 8022"]
    cmd_base.extend(rargs.split())
    if dry_run:
        cmd_base.append("--dry-run")

    jobs = get_jobs([Path(file).resolve() for file in files], target_loc)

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
