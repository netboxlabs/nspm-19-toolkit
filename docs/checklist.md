---
description: "A one-page checklist of NSPM-19 deadlines and deliverables for the Action Officer."
---

# NSPM-19 agency checklist

*For the Action Officer. Dates were computed from the memo date of December 11, 2026, so confirm them with your counsel. Items marked "(recommended)" are NetBox Labs suggestions, not memo requirements.*

[Download the PDF](https://github.com/netboxlabs/nspm-19-toolkit/raw/main/docs/assets/nspm-19-checklist.pdf){ .md-button .no-print }

## By Dec 26, 2026 (day 15)

- [ ] Senior official designated as Action Officer and identified to the NCD and NSC/HSC staff (6(b))
- [ ] Working team named: network, cloud, OT and facilities, SecOps, system owners (recommended)
- [ ] Inventory platform running inside the authorization boundary, with the ISSO's agreement on handling (2(b)). Already have NetBox? Use it. (recommended)

## By Jan 10, 2027 (day 30): internet-facing inventory (2(a)(i))

- [ ] All registered and cloud public address space declared
- [ ] Known sources loaded: NAT and VIP tables, public DNS, CMDB, cloud inventories (recommended)
- [ ] Automated discovery in use where appropriate, with recurring scans that include an outside-in view
- [ ] Every internet-facing address linked to an asset, a FISMA system, and an owner, with IT or OT marked
- [ ] Inventory creation date recorded (on our reading, it starts the 2(a)(vi) clock) (recommended)

## By Feb 9, 2027 (day 60)

- [ ] High-impact systems (FIPS 200) identified in the inventory (2(a)(v))
- [ ] Deep-scan parameters documented for high-impact systems: scope, depth, frequency, validation, ranking (2(a)(vii))
- [ ] High-impact systems scanned, and findings validated and ranked in system context (2(a)(vii))

## Within 60 days of the inventory

- [ ] Risk assessment of each high-impact system, with remediation or documented controls (2(a)(vi))

## By Mar 11, 2027 (day 90): risk assessment (2(a)(ii))

- [ ] Comprehensive risk assessment of every internet-facing system
- [ ] Written plan for scanning non-high-impact systems (2(a)(viii)) (recommended)

## Then, on a risk-prioritized timeline (2(a)(ii)(A)–(C))

- [ ] Unnecessary internet exposure removed: management interfaces, databases, OT protocols, and legacy services first
- [ ] Remediation where feasible; otherwise controls implemented and documented

## By Jun 9, 2027 (day 180)

- [ ] Vulnerability analysis complete for non-high-impact systems, per a written risk-prioritized plan (2(a)(viii))

## By Dec 11, 2027 (month 12)

- [ ] Outdated and end-of-life systems removed or replaced as rapidly as practicable, subject to appropriations, per the prioritized roadmap (2(a)(iii)). Start the roadmap now, because procurement takes time.

## Ongoing

- [ ] Written summaries through the Action Officer: findings, completed actions, and milestones (2(a)(iv)); coverage and gaps, risk results, validated vulnerabilities, and corrective actions (2(a)(ix))
- [ ] Inventory kept current: scheduled discovery, daily triage of new addresses, periodic exposure reviews
- [ ] Inventories and assessments marked and protected according to their sensitivity (2(b))

<small>NSPM-19 Compliance Toolkit · netboxlabs.com · CC BY 4.0. This checklist reflects NetBox Labs' reading of the memo. It is guidance, not legal advice.</small>
