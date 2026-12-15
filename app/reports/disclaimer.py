"""The disclaimer every report prints.

It is printed at the foot of every printed page (a page-margin box, see print.css),
in the footer of every section on screen and in full on the last page. The
wording is final for 27.0.0 (Legal's version 2). Changing it is a change of this
file and of the golden reports. It is a neutral baseline: the MSP's own agreement
with its client sets the terms between them, and an MSP may change this text.
"""

DISCLAIMER = (
    "Prepared by the provider named on the cover for its client, this report "
    "summarises the security settings shown by the evidence imported for that "
    "client, as of the pack date. Statuses come from automated checks of that "
    "evidence only: anything not in it was not reviewed, and items marked Not "
    "checked were not verified. Results are only as complete and accurate as that "
    "evidence. This report is not a certification, audit or attestation, does not "
    "confirm compliance with any standard or law, and is no guarantee that systems "
    "are secure or that incidents will not happen. It is not legal, insurance or "
    "financial advice. The client is responsible for its answers to an insurer, "
    "including any based on this report."
)

# The only mention of the product on a client-facing page: a text line, no logo.
GENERATED_WITH = "Generated with revrook"
