"""Read selected cgroup v2 files from an explicitly chosen directory.

Python 3.10+. Reads only; does not create groups or change resource settings.
"""

import argparse
import json
from pathlib import Path

FILES = (
    "cgroup.controllers", "cgroup.subtree_control", "cgroup.procs",
    "cpu.max", "cpu.stat", "memory.current", "memory.high", "memory.max",
    "memory.swap.max", "memory.events", "pids.current", "pids.max",
)


def snapshot(directory):
    result = {}
    for name in FILES:
        try:
            result[name] = {"value": (directory / name).read_text(encoding="utf-8").strip()}
        except FileNotFoundError:
            result[name] = {"status": "missing"}
        except OSError as error:
            result[name] = {"status": "unreadable", "error": type(error).__name__}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Existing cgroup v2 directory to read")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("directory must be an existing directory")
    print(json.dumps(snapshot(args.directory), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
