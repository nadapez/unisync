from rich import traceback

traceback.install(show_locals=True)

import subprocess as sp
from collections import defaultdict
from logging import INFO, WARNING, basicConfig, getLogger
from pathlib import Path

import click
from click import argument, command, option

from .model.jobdict import JobDict
from .model.location import LocatedPath, Location
from .model.route import Route
from .model.sync_model import SyncModel
from .model.types import AbsolutePath

RSYNC_OPT = "-rvit"
dat = "dat"  # TODO remove variable

sync_model = SyncModel()

sync_model.add_location(
    name="phone",
    mount_point="/mnt/internal",
    remote_path="u0_a586@192.168.0.47:/storage/emulated/0",
    namespace="phone",
)

sync_model.add_location(
    name="home",
    mount_point="/home/nadapez",
)

sync_model.add_location(
    name="lg",
    mount_point="/mnt/lg",
    namespace=dat,  # TODO remove variable
)
sync_model.add_location(name="d", mount_point="/d", namespace=dat)
sync_model.add_location(name="e", mount_point="/mnt/e", namespace=dat)
sync_model.add_location(name="ext", mount_point="/mnt/ext")
sync_model.add_location(name="hdd", mount_point="/mnt/hdd", namespace=dat)


def get_jobs(apaths: list[AbsolutePath], target_location: Location) -> JobDict:

    jobs = JobDict()

    for apath in apaths:
        located_path = sync_model.locate_path(apath)
        source_location = located_path.location
        namespace = located_path.namespace
        tail_path = located_path.tail_path

        if target_location is source_location:
            raise ValueError("Source and target locations cannot be the same")

        route = Route(
            source=source_location,
            target=target_location,
            namespace=namespace,
        )
        jobs.add(route, tail_path)

    return jobs


@click.command()
@option("--dry-run", "-n", is_flag=True)
@option("--verbose", "-v", is_flag=True)
@option("--target_alias", "-t", required=True)
@option("--rargs", "-A", default="")
@argument("files", nargs=-1)
def main(target_alias, files, dry_run, verbose, rargs):
    if verbose:
        basicConfig(level=INFO)
    else:
        basicConfig(level=WARNING)

    logger = getLogger(__name__)
    info = logger.info

    target_loc: Location | None = sync_model.get_location_by_name(target_alias)

    if target_loc is None:
        raise ValueError(
            f"Location {target_alias} not found.\n"
            f"Valid locations: {list(sync_model.locations.keys())}"
        )

    info(f"Dry run: {dry_run}")
    info(f"Verbose: {verbose}")

    cmd_base = ["rsync", RSYNC_OPT, "--files-from=-", "-essh -p 8022"]
    cmd_base.extend(rargs.split())
    if dry_run:
        cmd_base.append("--dry-run")

    jobs: JobDict = get_jobs([AbsolutePath(file) for file in files], target_loc)

    if not jobs:
        print("No files to sync")
        return

    for route, files in jobs.items():
        cmd = cmd_base.copy()

        cmd.append(route.source_path.as_posix())
        cmd.append(route.target_path.as_posix())

        input_text = "\n".join(str(f) for f in files) + "\n"
        print()
        print(" ".join(cmd), '<<< "')
        print(input_text)
        input('"')

        sp.run(cmd, input=input_text, text=True)
        print("---")


if __name__ == "__main__":
    main()
