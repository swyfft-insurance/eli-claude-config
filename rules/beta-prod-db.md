---
audited-by: [code-complete]
---

# Beta / Dev / Prod-Copy Database Access

## Data Availability
Investigate prod records (quotes, policies, prod failures) against prod-copy, which holds real prod data read-only. Use beta only when the subject is the beta environment itself (beta-only bugs, pre-release verification). Beta can also miss records. Prod is copied to beta every Sunday (`release-schedule.md` § "The weekly schedule"), so beta has only the prod records that existed before the most recent refresh. Never query beta as a shortcut because you can reach it and Eli has to run prod-copy: when the question needs prod data, hand Eli the prod-copy query.

**A record created on beta is gone after the next weekly refresh.** Query beta only for records created since the most recent refresh. An older record's history is only in the logs.

## Ad-hoc Queries Against Remote Databases
Follow `db-querying.md` § "Remote Database Queries". Never ask the user to run a query against prod itself; prod-copy is the target.

### Prod-Copy Database

| Property | Value |
|---|---|
| Server | `swyfftsqleastus2.database.windows.net` |
| Authentication | Microsoft Entra MFA |
| User | `eli.koslofsky@swyfft.com` |
| Encrypt | Mandatory (Trust Server Certificate) |
| Access | **read-only** |

### IMS Prod-Copy Database (on-prem)
IMS is on-prem SQL Server, and the Azure prod-copy has no IMS tables. Use `SwyfftImsStaging` (refreshed from prod every Sunday) for any query mirroring prod IMS-reading code (storm exclusions, IMS claim lookups, `tblQuotes` / `tblClaims_Claim` / `tblClaimInformation` / `lstClaims_CatastropheCodes`). Prefer it over `SwyfftImsTest` on the same server, which has been out of sync.

| Property | Value |
|---|---|
| Server | `swyfftimstestdb.swyfft.com` |
| Authentication | Windows Authentication (Kerberos / AD) |
| Database | `SwyfftImsStaging` (Sunday-refreshed prod copy) |
| Trust Server Certificate | Yes |
| Access | **read-only** in practice (refresh target, not the prod write source) |

**SSMS**: Server `swyfftimstestdb.swyfft.com`, Windows Authentication, Options → Connection Properties → Connect to database → `SwyfftImsStaging`, check Trust Server Certificate.

**sqlcmd** (Windows Authentication; VPN required; on Linux/WSL run `kinit eli.koslofsky@CORP.SWYFFT.COM` first):
```bash
sqlcmd -S swyfftimstestdb.swyfft.com -d SwyfftImsStaging -E -C -Q "SELECT ..."
```
