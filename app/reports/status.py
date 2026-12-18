"""The status labels of a report and how a control gets one.

A reader who is not technical sees one of four labels, always with an icon and the
words, never a colour alone: Protected, Needs attention, Not protected, Not checked.
A control a reviewer marked not applicable is listed as Not applicable (also icon and
words) and is left out of every count.

The rule that matters: a control is Protected only when its status is pass, its
evidence has a date that is not after the pack date, and the evidence is not out of
date. A control without dated evidence, or whose evidence is older than its maximum
age (expired), is Not checked whatever its result; with current dated evidence a
fail is Not protected and a partial Needs attention. A status can therefore never be
a claim without dated, current evidence.
"""

from dataclasses import dataclass
from datetime import datetime
from fractions import Fraction

from app.scoring.model import ControlInput, ControlScore


@dataclass(frozen=True)
class StatusLabel:
    """A label for a reader: the words and the icon that goes with them."""

    key: str
    text: str
    icon: str


PROTECTED = StatusLabel("protected", "Protected", "check")
NEEDS_ATTENTION = StatusLabel("needs-attention", "Needs attention", "alert")
NOT_PROTECTED = StatusLabel("not-protected", "Not protected", "cross")
NOT_CHECKED = StatusLabel("not-checked", "Not checked", "question")
NOT_APPLICABLE = StatusLabel("not-applicable", "Not applicable", "dash")

LABELS = (PROTECTED, NEEDS_ATTENTION, NOT_PROTECTED, NOT_CHECKED, NOT_APPLICABLE)
COUNTED_LABELS = (PROTECTED, NEEDS_ATTENTION, NOT_PROTECTED, NOT_CHECKED)

# The evidence type, from the quality factor of the scoring model.
AUTOMATIC_EXPORT = "Automatic export"
ASSURANCE_BY_QUALITY = {
    Fraction(1): AUTOMATIC_EXPORT,
    Fraction(9, 10): "Manual artefact",
    Fraction(3, 5): "Attestation",
}


def assurance_of(item: ControlInput) -> str:
    """How the evidence was made: an export, a dated artefact or an attestation."""
    return ASSURANCE_BY_QUALITY.get(item.quality, "Other evidence")


def has_dated_evidence(item: ControlInput, as_of: datetime) -> bool:
    """Whether the evidence has a date, and a date that is not after the pack date."""
    return item.evidence_at is not None and item.evidence_at <= as_of


def label_for(item: ControlInput, scored: ControlScore, as_of: datetime) -> StatusLabel:
    """The label of one control at the pack date."""
    if item.status == "na":
        return NOT_APPLICABLE
    if item.status == "unknown" or not has_dated_evidence(item, as_of):
        return NOT_CHECKED
    if scored.stale:
        # Older than the maximum age: the pages say the evidence expired, so the
        # control is Not checked whatever its result was (the score still counts a
        # pass for less until twice the maximum age; only the label is one).
        return NOT_CHECKED
    if item.status == "fail":
        return NOT_PROTECTED
    if item.status == "partial":
        return NEEDS_ATTENTION
    return PROTECTED
