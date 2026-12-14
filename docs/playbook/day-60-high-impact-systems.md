---
description: "Identify high-impact systems in the inventory, then assess the risks of each one."
---

# Day 60: High-impact systems

**Deadlines:**

- Identify high-impact systems by February 9, 2027 (sec. 2(a)(v)).
- Assess the risk of each high-impact system within 60 days of creating the inventory (sec. 2(a)(vi)).

## Identify (sec. 2(a)(v))

The memo defines high-impact systems by reference to FIPS 200. Under FIPS 199 and 200, a system is high-impact when any of its security objectives (confidentiality, integrity, or availability) is categorized high. Your agency already holds these categorizations in its FISMA system inventory and authorization packages, so this step mostly brings that knowledge into the same record as the internet-facing inventory.

1. For every FISMA system ID in your inventory, set **FIPS 199 impact** on its devices and VMs. Bulk edit by system makes this quick.
2. Run script **2. High-impact system register**. It returns:
    - **High-impact assets**, with exposure, risk rating, remediation status, and last scan
    - **Needs categorization:** internet-facing or unknown-exposure assets with no FIPS 199 impact yet. Each one is either part of a known system you haven't tagged, or a system nobody has categorized. The second kind is a finding in itself.
    - **Systems with inconsistent categorization:** components of one system that carry different impact levels. Usually that's a data-entry error, so check it.

Internet-facing assets come first, because the memo identifies high-impact systems "in creating the inventory required by subsection (a)(i)." We recommend categorizing the internal components of those same systems too. As we read sec. 2(a)(vii), the deeper scans cover the whole high-impact system, not only its public edge.

## Assess (sec. 2(a)(vi))

For each high-impact system, account for "known technical and operational risks and their potential impacts on the agency's mission." Record the results on each asset:

| Field | Use |
| --- | --- |
| Risk rating | Critical / high / medium / low, from your agency's methodology |
| Remediation status | Open, in progress, remediated, controls documented, exposure removed, or risk accepted |
| Controls (where remediation is not feasible) | What you implemented and documented under sec. 2(a)(vi)(B) |

"Risk accepted" is there for your agency's own records. It isn't one of the actions the memo names, so on our reading it doesn't close an item under sec. 2(a)(ii) or 2(a)(vi).

Put longer assessment notes in NetBox **journal entries** on the device or VM. They're timestamped and attributed, and they stay with the asset.

!!! note "On our reading, this clock starts at inventory creation"
    As we read sec. 2(a)(vi), its 60 days run from "the creation of the inventory," not from the memo date. Confirm this with your counsel. If you finished the inventory on day 30, plan to finish the high-impact assessments by about day 90.

## Completion criteria

- [ ] Every internet-facing asset has a FIPS 199 impact, and the "needs categorization" list is empty
- [ ] Every high-impact asset has a risk rating and a remediation status
- [ ] Controls are documented wherever timely remediation isn't feasible

**Next:** [Day 60: Deep scan scoping](day-60-deep-scan-scoping.md)
