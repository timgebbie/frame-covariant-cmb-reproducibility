"""The generated release status shows every release its register names (T-221).

`scripts/make_release_status.py` rendered its sections from a typed tuple of
releases. v1.3.0 was missing from it until 2026-10-20 (T-87), v1.4.0 until
2026-11-24, and v1.5.1 until its release commit: its row went to R and then to
S, and `provenance/RELEASE-STATUS-v1.md` showed neither. The releases are now
read from the register itself; these tests hold that, and hold the file to the
register it is generated from.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import make_release_status as status  # noqa: E402

STATUS = ROOT / "provenance" / "RELEASE-STATUS-v1.md"


def test_every_release_the_register_names_has_a_section():
    text = STATUS.read_text(encoding="utf-8")
    named = {a.release for a in status.ARTEFACTS}
    missing = sorted(r for r in named
                     if not re.search(rf"^## {re.escape(r)} — ", text, re.MULTILINE))
    assert not missing, (
        f"the register names {missing} and the generated status has no section "
        "for them: a generator that cannot emit a release is a register that "
        "silently omits it")


def test_the_releases_are_in_version_order_not_string_order():
    assert status._version_key("v1.10.0") > status._version_key("v1.9.0")
    order = status.releases(status.ARTEFACTS)
    assert order == sorted(order, key=status._version_key)
    assert {a.release for a in status.ARTEFACTS} <= set(order)


def test_the_committed_status_is_the_one_the_register_renders():
    assert STATUS.read_text(encoding="utf-8") == status.render(status.ARTEFACTS), (
        "provenance/RELEASE-STATUS-v1.md differs from what "
        "scripts/make_release_status.py renders; run it")
