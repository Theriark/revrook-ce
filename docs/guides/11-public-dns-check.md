# 11. The public DNS check

Three controls read the public mail records of a client's domains: `PC-EML-01` (an
SPF policy), `PC-EML-02` (DKIM signing, together with the Exchange export) and
`PC-EML-03` (a DMARC policy). Nobody exports those: revrook looks them up itself, from
the evidence page of the client, and stores the answer as evidence like any other
source. What is looked up, what leaves the installation and how a record is read is in
[dns-check](../dns-check.md).

## Run it once

1. Open the client and its tab **Evidence and imports**, and scroll to the card
   **Public DNS check** (under **Refresh these exports**).
2. Type the **Mail domains** of the client, up to 20, separated by commas or spaces.
3. **Extra DKIM selectors** is optional: `selector1` and `selector2` of Microsoft 365
   are always asked; add the selectors of another mail provider here.
4. Press **Run the DNS check**.

![The Public DNS check card on the evidence page at 1440 px, the mail domain typed, before the check runs](../images/evidence-1440-dns-check.png)

The check runs while the page waits (a run asks at most 400 DNS questions and takes
about a minute at most: it stops starting lookups after a minute, and the last one may
take up to five seconds more), then the page comes back with **The DNS check
ran and its result is stored as evidence**. In the **Sources** table, **Public DNS
check** is now current with today's date; in **Everything imported** the run is one
more item of the source the page shows as **Public DNS check**, in the hash chain of
the client.

![The card after the run at 1440 px: the message that the result is stored, over the domain of the client's saved weekly check](../images/evidence-1440-dns-check-done.png)

After a run the card does not show what that run asked. It shows the client's saved
weekly check: the **Mail domains** and the **Extra DKIM selectors** of the last run
with **Run it again every Monday** ticked, also once that weekly check is switched
off. A client with no saved weekly check has both fields empty after every run. A run
with the box unticked leaves the domains and selectors on the card as they were, but
when a weekly check was on it switches it off, so **Run it again every Monday** is no
longer ticked. `selector1` and `selector2` are asked on every run and are never shown
under **Extra DKIM selectors**. In the picture, Kestrel Print Ltd (synthetic) has a
weekly check saved for `example.com` with no extra selector (switched off), so the
card shows `example.com` and an empty field.

Only DNS questions leave revrook. They ask for the entered domain, its `_dmarc.` name,
the `_domainkey` names of the selectors, and the `include:` and `redirect=` targets of
its SPF record, followed through each included or redirected record in turn up to the
limit of ten lookups. No client name, pseudonym, file or score is ever in a question.
The facts of a run hold the domain as the client's pseudonym. A weekly check keeps the
domains in clear, cleaned (lower case, punycode, no trailing dot, each once), so the
card can show them. While `RAW_RETENTION_DAYS` is above 0, the file of the run,
domains in clear, is kept as it was made for that many days, then removed by the
nightly retention purge.

## Keep it current every Monday

The DNS evidence goes stale after 35 days. Tick **Run it again every
Monday, so the evidence stays current** before pressing the button: the run happens
now, and a **Public DNS check** schedule of the worker runs it again every Monday at 05:00 UTC
with the same domains and selectors. The schedule appears on the **System** page as
**Public DNS check of** and the client's name, with its last and next run ([7. Settings, System and the glossary](07-settings-system-and-glossary.md#system)),
and the message after the run says that it runs again every Monday.

To stop it, run the check again with the box unticked: the schedule is switched off,
and its domains and extra selectors stay in the form for the next run. A client whose
weekly check was never saved has the form empty after every run.

## Read the result

Open the checklist of the client, or the control itself, to read what the run found:
`PC-EML-01` counts the domains whose SPF passes, `PC-EML-02` needs DKIM signing in the
Exchange export and at least one selector record, and `PC-EML-03` takes the worst
DMARC state of the domains. A lookup that failed (a timeout, a resolver that does not
answer) is stored as unknown, never as a fail, so a bad run cannot turn a pass into a
fail; the newest run is the one that counts. The **Evidence Explorer** draws the DNS
check as a block of its own, joined to the three mail controls
([8. Scenes, the folded rail and the Evidence Explorer](08-scenes-rail-and-explorer.md#the-evidence-explorer)).

The same check runs through the API (`POST /api/v1/clients/{id}/dns-check`) and as a
schedule made through the API; the card is the same run, started from the page.

Back to the [guides](README.md).
