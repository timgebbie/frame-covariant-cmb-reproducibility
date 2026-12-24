"""The three backgrounds v1.7.0 runs the second order on, and where each one's records go.

`sec:v170-construction`: v1.6.0's steps run on Einstein--de Sitter and LCDM as they ran on
Planck. The interface keys the backgrounds `PLANCK`, `LCDM` and `CDM`; the last is
Einstein--de Sitter (Omega_m = 1, no radiation), and its records say so, so that no record can
be read as the CDM threading. Planck's records keep v1.6.0's file names; the others carry the
background in theirs.
"""

from __future__ import annotations

#: The interface's key -> the suffix of the background's record files ("" for Planck's).
SUFFIX = {"PLANCK": "", "LCDM": "lcdm", "CDM": "eds"}
#: The interface's key -> the background's name in a report.
NAME = {"PLANCK": "Planck", "LCDM": "LCDM", "CDM": "Einstein-de Sitter"}
#: What `--model` accepts, in the order the records list them.
CHOICES = ("PLANCK", "LCDM", "EdS")
#: The release that added the two new backgrounds' records.
SINCE = "v1.7.0"


def key(choice: str) -> str:
    """`--model`'s value -> the interface's key; EdS is the interface's `CDM`."""
    upper = choice.upper()
    if upper in ("EDS", "CDM"):
        return "CDM"
    if upper not in SUFFIX:
        raise ValueError(f"no background {choice!r}; one of {', '.join(CHOICES)}")
    return upper


def csv_rel(planck_rel: tuple[str, ...], model: str) -> tuple[str, ...]:
    """Planck's CSV path for Planck; for another background its suffix before `.csv`."""
    if not SUFFIX[model]:
        return planck_rel
    *head, name = planck_rel
    return (*head, name.removesuffix(".csv") + f"-{SUFFIX[model]}.csv")


def txt_rel(planck_rel: tuple[str, ...], model: str) -> tuple[str, ...]:
    """Planck's report path for Planck; for another background `<stem>-<suffix>-v1.7.0.txt`,
    the stem being Planck's name without its release."""
    if not SUFFIX[model]:
        return planck_rel
    *head, name = planck_rel
    stem = name.rsplit("-v", 1)[0]
    return (*head, f"{stem}-{SUFFIX[model]}-{SINCE}.txt")


def cache_tag(model: str) -> str:
    """The cache files' prefix: empty for Planck, so v1.6.0's caches keep their names."""
    return f"{SUFFIX[model]}-" if SUFFIX[model] else ""
