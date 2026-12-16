r"""What identifies the code that computed a result. One definition.

The stamps every generated file carries (`scripts/_fingerprint.py`) and the
provenance every interface result carries (`functions.spectra.interface`) both
name the computation by the bytes of every `.py` under `functions/`, walked
from disk in sorted order. **T-129** is why it is the tree and not the run: a
digest of the modules a process happened to import was blind, on the branch
that read a cache, to every module imported lazily on the branch that wrote it.
This is that walk, written once, so the two can never name different code.

A git commit is recorded beside the digest where one exists, and is not what
identifies the code: an extracted release archive has no `.git`, and a working
tree can differ from its commit. The digest is defined everywhere and changes
with any byte the computation could depend on.
"""

from __future__ import annotations

import hashlib
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]


def update_with_package(digest) -> None:
    """Feed every `.py` under `functions/`, path then bytes, into `digest`."""
    for path in sorted((ROOT / "functions").rglob("*.py")):
        digest.update(str(path.relative_to(ROOT).as_posix()).encode("utf-8"))
        digest.update(path.read_bytes())


def package_digest() -> str:
    """A 16-hex digest of the computation package, as the stamps hash it."""
    digest = hashlib.sha256()
    update_with_package(digest)
    return digest.hexdigest()[:16]


def git_commit() -> str | None:
    """The checkout's commit, or None outside a git checkout."""
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                             capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return None
    sha = out.stdout.strip()
    return sha if out.returncode == 0 and len(sha) == 40 else None
