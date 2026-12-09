"""T-218: the release archive is the same file on every machine.

The v1.5.0 archive built on Windows and on Linux held the same 357 files with
the same checksums and was two different files: each member's header named the
system that wrote it, and deflate's bytes are the zlib build's. Built here
twice, once as Windows would build it, it must be one file.
"""

from __future__ import annotations

import hashlib
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import make_release_archive as archive  # noqa: E402


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_the_archive_is_one_file_on_every_system(tmp_path, monkeypatch):
    here, _ = archive.build("0.0.0", tmp_path / "here.zip")
    # zipfile reads the platform when a member is made: 0 on Windows, 3 elsewhere.
    monkeypatch.setattr(sys, "platform", "win32")
    windows, count = archive.build("0.0.0", tmp_path / "windows.zip")
    assert zipfile.ZipInfo("x").create_system == 0     # the monkeypatch took
    assert _digest(here) == _digest(windows)
    with zipfile.ZipFile(windows) as handle:
        members = handle.infolist()
    assert len(members) == count
    for info in members:
        assert info.create_system == archive.UNIX
        assert info.compress_type == zipfile.ZIP_STORED
        assert info.date_time == archive.FIXED_TIMESTAMP
        assert info.external_attr == 0o644 << 16
