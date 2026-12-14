---
description: "Rate the risk of every internet-facing system, remove exposure that isn't needed, and remediate or document controls, highest risk first."
---

# Day 90: Risk and exposure

**Deadline:** March 11, 2027 (sec. 2(a)(ii))

> conduct a comprehensive risk assessment of each system identified through subsection (a)(i) of this section, and, on a risk-prioritized timeline: (A) where operationally feasible, remediate any vulnerabilities identified through this subsection; (B) where timely remediation is not operationally feasible, implement and document appropriate controls; and (C) remove any internet exposure that is not operationally necessary

Day 60 covered high-impact systems. As we read sec. 2(a)(ii), the 90-day deadline applies to a comprehensive risk assessment of **every** internet-facing system. The three kinds of action that follow run "on a risk-prioritized timeline," so we don't read the memo as requiring them all to be finished by day 90. Either way, start with the highest risks.

## Assess every internet-facing system

Use the same fields as for high-impact systems: **Risk rating**, **Remediation status**, and **Controls**. Record them on each device or VM. Script 6's "Risk-assessment results" section counts the internet-facing assets and lists those with no risk rating yet. For the full list with every field, export devices and VMs with **NSPM-19 asset inventory (CSV)** and filter its exposure column for `internet-facing`.

## (C) Remove exposure that isn't operationally necessary

This is often the fastest risk reduction available. Run script **3. Internet exposure review**. When prompted, choose your network device roles (routers, switches, firewalls, VPN). It flags:

| Finding | Severity | Why |
| --- | --- | --- |
| Network device management interface (SSH, Telnet, SNMP, NETCONF, gNMI) reachable from the internet | High | CISA BOD 23-02 directs agencies to remove these interfaces from the internet or protect them |
| Web port on a network device | Medium | It could be a service, like a VPN portal, or the management UI. Confirm which. |
| Cleartext or legacy remote access (Telnet, FTP, TFTP, r-services) | High | Rarely necessary, and trivially abused |
| Remote administration (SSH, RDP, VNC, WinRM, IPMI, NETCONF, gNMI) on any asset | High | A common initial-access path |
| Network management (SNMP) on any asset | High | SNMP exposes configuration and is often weakly authenticated |
| Databases and caches, file sharing and directory services | High | Almost never need to face the internet |
| Container and orchestration control planes (Docker API, etcd, Kubernetes API, kubelet) | High | Exposure can mean full compromise |
| Industrial / OT protocols (Modbus, DNP3, S7, BACnet, EtherNet/IP, IEC 104, Niagara Fox) | High | OT protocols generally lack authentication |
| Internet-facing with no documented justification | Medium | Sec. 2(a)(ii)(C) calls for removing exposure that isn't operationally necessary, so document why it is |
| Open ports on an address with unclassified exposure | Medium | Classify it first |

For each finding, either:

- **Remove the exposure:** close the port or rule, move management to an out-of-band network, or put the service behind a VPN or zero-trust access proxy. Then set **Remediation status** to `exposure-removed` and record what changed in a journal entry. The next discovery run or nmap import confirms the port is closed, and the toolkit removes it from the address's observed open ports.
- **Keep it, with reasons:** write the **Exposure justification**, restrict sources where you can, record the controls, and set **Exposure last reviewed**.

## (A) Remediate where feasible

Patch, upgrade, or reconfigure, then set **Remediation status** to `remediated`. Prioritize in this order:

1. Validated findings on internet-facing, high-impact assets
2. Vulnerabilities known to be exploited (see CISA's Known Exploited Vulnerabilities catalog and BOD 26-04 in [Related federal guidance](../related-guidance.md))
3. Everything else, by risk rating

## (B) Where you can't remediate in time, document controls

Record compensating controls in **Controls (where remediation is not feasible)**: segmentation, WAF rules, source restrictions, enhanced monitoring, or disabled features. Set **Remediation status** to `controls-documented`. If the asset is outdated or end-of-life, make sure it's on the [end-of-life roadmap](month-12-eol-roadmap.md) with a replacement target date.

## Completion criteria

- [ ] Every internet-facing asset has a risk rating (the day-90 requirement, as we read it)
- [ ] Each high-severity finding in script 3 has an owner and a dated plan: exposure removed, or justified with documented controls
- [ ] Remediation status is current on every assessed asset

**Next:** [Day 180: Everything else](day-180-non-high-impact.md)
