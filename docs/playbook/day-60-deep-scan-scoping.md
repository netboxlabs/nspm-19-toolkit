---
description: "Set the parameters for deeper vulnerability scans of high-impact systems, and use NetBox to scope the scans and record the results."
---

# Day 60: Deep scan scoping

**Deadline:** February 9, 2027 (sec. 2(a)(vii))

> establish the parameters for deeper vulnerability scans and analysis of artifacts associated with high-impact systems, and, using such tools, analyze system artifacts and validate and rank findings by the degree of risk the findings raise in the particular context of the affected systems

NetBox doesn't scan. Your scanners do that: CDM tools, Tenable, Greenbone/OpenVAS, Nuclei, or whatever your agency uses. NetBox handles the two things scanners can't do alone. It decides **what to scan and in what order**, from an inventory that's actually current, and it keeps the **results with the asset**, so findings can be ranked "in the particular context of the affected systems."

!!! note "Sec. 2(a)(vii) comes due before sec. 2(a)(vi)"
    Sec. 2(a)(vii) asks you to draw on the high-impact identification in (a)(v) and the risk assessments in (a)(vi). But (vii) is due at day 60, and on our reading (vi) is due 60 days after the inventory, around day 90. We suggest scoping the scans from the (a)(v) identification first, then refining the ranking as (a)(vi) assessments come in.

## Set the parameters

Write them down. We expect your sec. 2(a)(ix) summary to draw on them.

| Parameter | Suggested starting point |
| --- | --- |
| Scope | Every address of every high-impact system, internal and external |
| Depth | Authenticated scans where credentials are available, plus configuration and software inventory analysis ("artifacts") |
| Frequency | Every 14 days is a reasonable baseline. It matches the vulnerability enumeration cycle many agencies already run under BOD 23-01. |
| Validation | A person confirms each critical or high finding before it counts |
| Ranking | Severity combined with exposure, impact, and known exploitation |

## Generate the targets

Run script **4. Deep vulnerability scan scope**. It sorts every device and VM into phases:

| Phase | What | Memo |
| --- | --- | --- |
| 1 | High-impact and internet-facing | 2(a)(vii) |
| 2 | Other high-impact | 2(a)(vii) |
| 3 | Other internet-facing | 2(a)(viii) |
| 4 | Everything else | 2(a)(viii) |

Within each phase, it orders assets by risk rating, then by open validated findings, then by oldest scan. Choose **Target list** output for a plain list of addresses that any scanner accepts (`nmap -iL`, an OpenVAS target, or a Nessus scan). Leave **Only due** checked to skip assets scanned within your rescan window.

For ad hoc lists, filter any IP list in NetBox and export it with the **NSPM-19 scanner targets** export template.

## Record the results

After each scan and validation pass, update each scanned device or VM:

- **Last vulnerability scan:** the scan date
- **Validated critical/high findings:** the count of open, validated critical or high findings
- **Risk rating** and **Remediation status:** updated in light of the findings

For many assets at once, use bulk edit or CSV import (with columns for the NetBox ID and the custom fields). Keep the detailed findings in your vulnerability management tool, and record the ticket or report reference in a journal entry.

## Completion criteria

- [ ] Scan parameters are documented
- [ ] Every phase 1 and phase 2 asset has a scan date and a findings count
- [ ] Findings are validated and ranked, with remediation status updated

**Next:** [Day 90: Risk and exposure](day-90-risk-and-exposure.md)
