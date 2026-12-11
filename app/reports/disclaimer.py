"""The disclaimer every report prints.

It is printed at the foot of every printed page (a page-margin box, see print.css),
in the footer of every section on screen and in full on the last page. The
wording is final for 27.0.0. Changing it is a change of this file and of the
golden reports.
"""

DISCLAIMER = (
    "This report summarises the security settings shown by the evidence imported "
    "for this client, as of the pack date. Statuses come from automated checks of "
    "that evidence only: anything not in it was not reviewed, and items marked Not "
    "checked were not verified. Results are only as complete and accurate as the "
    "evidence imported. This report is not a certification, audit or attestation, "
    "does not confirm compliance with any standard or law, and is no guarantee that "
    "systems are secure or that incidents will not happen. It is not legal, "
    "insurance or financial advice. You are responsible for the accuracy of answers "
    "given to an insurer."
)

# The only mention of the product on a client-facing page: a text line, no logo.
GENERATED_WITH = "Generated with revrook"
