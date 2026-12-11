"""The public repository holds no internal references.

The repository and every file the application serves are public. Issue-tracker keys,
the names of people, internal tools and internal documents say nothing to a reader
and point at infrastructure and process that are not public. A comment says what is
meant instead (the fix, the feature, the scoring design).
"""

import re
from pathlib import Path

from repo_files import ROOT, text_files

THIS_FILE = Path(__file__).resolve()
# Built from parts so that this file does not hold what it looks for.
TICKET = re.compile(
    r"\b(?:" + "|".join(("THE", "REV", "NCE", "TWEB")) + r")-[0-9]+\b", re.IGNORECASE
)
PERSON = re.compile(r"\b(?:" + "|".join(("Rub" + "en", "Gon[cç]" + "alo")) + r")\b")
INTERNAL = re.compile(
    "|".join(("next" + "cloud", "rnd-" + "report", "phase-" + "plan")), re.IGNORECASE
)
# What a browser downloads must not speak of the build plan either.
PLAN = re.compile(
    "|".join((r"\bph" + r"ase [0-9]+", "other " + "Theriark apps")), re.IGNORECASE
)
STATIC = ROOT / "app" / "static"
VENDOR = STATIC / "vendor"


def found(paths: list[Path], *patterns: re.Pattern[str]) -> list[str]:
    hits = []
    for path in paths:
        if path.resolve() == THIS_FILE:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.splitlines(), start=1):
            if any(pattern.search(line) for pattern in patterns):
                hits.append(f"{path.relative_to(ROOT).as_posix()}:{number}")
    return hits


def test_no_tracked_file_names_a_ticket_a_person_or_an_internal_tool() -> None:
    # Every text file git tracks: code, comments, tests, workflows, data and docs.
    files = text_files()
    assert len(files) > 100, "the repository's text files were not found"
    assert found(files, TICKET, PERSON, INTERNAL) == []


def test_the_served_stylesheets_and_scripts_carry_no_internal_wording() -> None:
    served = [
        path
        for path in STATIC.rglob("*")
        if path.is_file()
        and path.suffix in {".css", ".js", ".ps1", ".sh"}
        and VENDOR not in path.parents
    ]
    assert served, "the static folder holds no stylesheet or script"
    assert found(served, TICKET, PERSON, INTERNAL, PLAN) == []


def test_the_patterns_find_what_they_look_for() -> None:
    assert TICKET.search("fixed in " + "THE" + "-735")
    assert TICKET.search("fixed in " + "the" + "-735")
    assert not TICKET.search("PC-DEV-03 and CVE-2026-126360")
    assert PERSON.search("found by " + "Rub" + "en")
    assert INTERNAL.search("the " + "Next" + "cloud assets")
    assert PLAN.search("since " + "ph" + "ase 9")
