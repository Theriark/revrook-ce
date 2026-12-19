# 10. Export Microsoft 365 with the script

Six of the sources revrook reads come from one Microsoft 365 tenant: the Entra
registration report, the Secure Score, the Intune devices, the Conditional Access
policies, the directory roles and the Exchange Online settings. Instead of exporting
each by hand, one read-only PowerShell run writes all six files into a folder, ready
to drop on **Import evidence** ([3. Import evidence](03-import-evidence.md)). What
each file holds and which controls read it is in
[importers](../importers.md#the-five-microsoft-sources) (the five Graph files) and [importers](../importers.md#exchange-export-prefix-exchange) (the Exchange Online settings CSV).

The script is `app/static/scripts/export-m365.ps1` in the repository, and every
installation serves it at `/static/scripts/export-m365.ps1`; the button **Microsoft 365
export script** in the head of **Supported exports** on Import evidence points there.

## What you need

- PowerShell 7 (or Windows PowerShell 5.1) on your own machine, with the modules
  `Microsoft.Graph.Authentication` and `ExchangeOnlineManagement`:

  ```powershell
  Install-Module Microsoft.Graph.Authentication, ExchangeOnlineManagement -Scope CurrentUser
  ```

- An account of the client tenant that can read it. The Graph scopes the script asks
  for are read-only: `AuditLog.Read.All`, `SecurityEvents.Read.All`,
  `DeviceManagementManagedDevices.Read.All`, `Policy.Read.All` and
  `RoleManagement.Read.Directory`. Exchange needs a role that can read the organisation
  settings (View-Only Organization Management, or Global Reader). The protection alerts
  come from Security & Compliance PowerShell; leave them out with `-SkipAlerts` when
  that is not available.

The script only reads: it changes no setting of the tenant. It signs in with your own
account, up to three times (Microsoft Graph, Exchange Online, Security & Compliance), in
the sign-in window PowerShell opens or, with `-UseDeviceCode`, with a code you enter in
any browser; it writes no password, token or secret.

## Run it, in four steps

1. Open **Import evidence** and press **Microsoft 365 export script** in the head of
   **Supported exports**. A downloaded
   script may need `Unblock-File ./export-m365.ps1` before PowerShell runs it.
2. Run it with the folder to write into, and the tenant when it is not your own:

   ```powershell
   ./export-m365.ps1 -OutputFolder ./contoso-2026-11 -TenantId contoso.onmicrosoft.com
   ```

   `-SkipExchange` writes only the five Graph files; `-SkipAlerts` leaves the
   protection alerts out of the Exchange file. Add `-UseDeviceCode` when no sign-in
   window appears (Windows opens it through its account manager, which an embedded
   terminal, a remote session or a server may not show): each sign-in then prints a
   short code to enter at https://microsoft.com/devicelogin in any browser.
   A tenant may block sign-in by code (Microsoft answers with error 530035, as a
   Conditional Access or security-defaults rule); then run the script without the
   switch in a normal PowerShell window, where the sign-in window does appear.
3. Sign in when Microsoft Graph asks, again when Exchange Online asks, and a third time
   when Security & Compliance asks for the protection alerts (with `-UseDeviceCode`,
   each of the three prints its own code). `-SkipAlerts` leaves the third sign-in out,
   and `-SkipExchange` the second and the third. Exchange Online signs in through your
   browser (module 3.7 or later). The script prints each file with the number of
   records it holds, then `Done`.
4. Open **Import evidence**, choose the client and choose or drop the files of the
   folder on the import area. Each file is recognised by its content; the five
   JSON files keep the time they were made (`capturedAt`), so their evidence is dated
   correctly, and the Exchange CSV carries its own `exported_at` on every line.

![The result of an import at 1440 px, with a Conditional Access and an Intune export among the files; the Microsoft 365 files land the same way](../images/imports-1440-result.png)

## What is written

| File | Read from | Holds |
| --- | --- | --- |
| `entra-registration.json` | Graph `reports/authenticationMethods/userRegistrationDetails` | who has registered MFA and which methods |
| `secure-score.json` | Graph `security/secureScores` | the newest Secure Score reading |
| `intune-devices.json` | Graph `deviceManagement/managedDevices` | the managed devices, with their compliance, encryption and operating system; the fields are selected, so no serial number, IMEI or phone number is written |
| `conditional-access.json` | Graph `identity/conditionalAccess/policies` | the Conditional Access policies and their state |
| `directory-roles.json` | Graph `directoryRoles` with their members | the directory roles and who holds them |
| `exchange-export.csv` | Exchange Online, and Security & Compliance for the alerts | DKIM signing per domain, the Defender for Office 365 policies (anti-phishing, Safe Links, Safe Attachments) when the tenant has them, the outbound spam policy with its automatic forwarding setting, the mailboxes by their directory id with whether they forward mail (any forwarding address, inside or outside the organisation, is written as external forwarding) and whether the account is enabled, the audit configuration and the protection alerts |

A source the tenant has no licence for is skipped with a warning and the others are
still written: the registration report and the Conditional Access policies need Entra
ID P1 or P2, the devices need Intune. Its controls stay Not checked.

A tenant with nothing to report in one of them (no Conditional Access policy, for
example) still gets its file, with an empty `value`; Import evidence recognises it by
its `@odata.context` and stores it. An empty Conditional Access file is not read as
security defaults: the export does not hold that setting, so with no policy the two
controls it decides, MFA enforced and legacy sign-in blocked, stay Not checked. The
quarterly review lists them, while that export has not expired, under **Read, but
the export does not decide these controls**, with the Conditional Access export they were read from and the reason:
"The Conditional Access export has no policy and does not show whether security
defaults are on: that setting is not in the export." They wait for no export.

## Privacy

The script reads the tenant and writes the files on your machine only; revrook never
connects to Microsoft 365 itself. The files hold identifiers of users, devices and
mailboxes. The facts revrook reads from them hold the client's pseudonyms, not the
original values; a file kept while `RAW_RETENTION_DAYS` is above 0 is stored as
uploaded, with the identifiers in clear, until a `retention-purge` run (daily at 03:30
UTC by default) after that many days have passed removes it; one run removes at most
50,000 files, so a larger backlog waits for the next runs
([configuration](../configuration.md)). The Intune export leaves serial numbers, IMEIs
and phone numbers out before the file is written. Keep the folder where your own
policy keeps client exports, and delete it once imported: revrook keeps what it needs
under the retention of the installation ([operations](../operations.md)).

Next: [11. The public DNS check](11-public-dns-check.md).
