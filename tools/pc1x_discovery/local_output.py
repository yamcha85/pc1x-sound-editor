"""Keep private reports outside checkouts and create every report exclusively."""

import json
from pathlib import Path


def private_path(path):
    resolved = Path(path).resolve()
    if any((directory / ".git").exists() for directory in (resolved, *resolved.parents)):
        raise ValueError("keep local_only evidence outside Git")
    return resolved


def new_output(path, *, private=False, inputs=()):
    path = Path(path)
    resolved = path.resolve()
    if resolved in {Path(source).resolve() for source in inputs}:
        raise ValueError("output must differ from input files")
    if private:
        private_path(resolved)
    if path.is_symlink() or resolved.exists():
        raise FileExistsError("output must be a new file")
    return resolved


def write_json(path, value, *, private=False, inputs=()):
    resolved = new_output(path, private=private, inputs=inputs)
    with resolved.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")
