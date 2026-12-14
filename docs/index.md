---
description: "A free, practical guide for federal civilian agencies building the inventory and risk program that NSPM-19 requires, with open source tools you can deploy this week."
---

# NSPM-19 Compliance Toolkit

On December 11, 2026, the President signed [National Security Presidential Memorandum 19](https://www.whitehouse.gov/presidential-actions/2026/12/national-security-presidential-memorandum-nspm-19/), *Strengthening American Cybersecurity in the Era of Super Intelligence*. Its first agency deadline arrives fast. Within 30 days, the memo directs each federal civilian agency (sec. 2(a)(i)) to:

> identify and create a dynamically maintained inventory of internet-facing information technology (IT) [...] and operational technology (OT) [...] systems, using automated discovery methods where appropriate

Risk assessments, high-impact system analysis, deeper vulnerability scanning, removal of unnecessary internet exposure, and an end-of-life replacement roadmap follow over the next twelve months. All of it depends on the first step: an accurate, current record of what you have and what the internet can reach.

That record is what [NetBox](https://github.com/netbox-community/netbox) was built for. NetBox is the open source system of record for networks and infrastructure, trusted by more than 10,000 organizations for over a decade. This toolkit shows how to use it, and the free tools around it, to meet each NSPM-19 requirement as we understand it. It reflects our own reading of the memo, not an official interpretation ([more](#about-this-toolkit)).

## What's in the toolkit

- **[The plan at a glance](plan-at-a-glance.md):** each requirement in timeline order, with the memo section, what we understand it to require, and how the toolkit helps.
- **[The playbook](playbook/index.md):** step by step, deadline by deadline, from getting NetBox running to month 12.
- **[The toolkit on GitHub](https://github.com/netboxlabs/nspm-19-toolkit):** working code. A one-command NetBox setup, seven NSPM-19 scripts, discovery configuration, an nmap importer, and AI integration. All of it is Apache 2.0 licensed. Download a numbered release from the [releases page](https://github.com/netboxlabs/nspm-19-toolkit/releases).
- **[Printable checklist](checklist.md):** one page for your Action Officer.

## The timeline

Deadlines run from the memo's date, December 11, 2026.

| When | Date | What | Memo |
| --- | --- | --- | --- |
| First week | Now | Get NetBox running (unless your agency already has it) and prepare it for NSPM-19 | (2(b) applies) |
| Day 15 | Dec 26, 2026 | Designate a senior official as Action Officer | 6(b) |
| Day 30 | Jan 10, 2027 | Dynamically maintained inventory of internet-facing IT and OT systems | 2(a)(i) |
| Day 60 | Feb 9, 2027 | Identify high-impact systems (FIPS 200) in that inventory | 2(a)(v) |
| Day 60 | Feb 9, 2027 | Set parameters for deeper vulnerability scans of high-impact systems; analyze, validate, and rank findings | 2(a)(vii) |
| Inventory + 60 days | depends on your inventory date | Risk assessment of each high-impact system | 2(a)(vi) |
| Day 90 | Mar 11, 2027 | Comprehensive risk assessment of each internet-facing system. Then, on a risk-prioritized timeline: remediate, document controls, or remove exposure. | 2(a)(ii) |
| Day 180 | Jun 9, 2027 | Complete vulnerability analysis of non-high-impact systems | 2(a)(viii) |
| Month 12 | Dec 11, 2027 | Outdated and end-of-life systems removed or replaced "as rapidly as practicable, subject to the availability of appropriations," per a prioritized roadmap | 2(a)(iii) |
| No fixed date | | Written summaries to the National Cyber Director and NSC/HSC staff through the Action Officer | 2(a)(iv), 2(a)(ix) |

!!! note "About these dates"
    NetBox Labs computed these calendar dates from the memo's day counts. Confirm them with your agency's Action Officer and counsel, and watch for implementing guidance.

## Start today

1. **Stand up NetBox** inside your authorization boundary ([Get NetBox running](playbook/get-netbox-running.md)). If your agency already runs NetBox, use it.
2. **Prepare NetBox** ([details](playbook/prepare-netbox.md)). One command adds the NSPM-19 fields, tags, saved filters, and export templates. It never deletes anything, and it leaves your own settings alone unless you ask it to overwrite them.
3. **Declare your public address space.** Record your agency's registered public prefixes in NetBox and tag them `nspm19-agency-public`. Everything else is measured against them.
4. **Load what you already know:** spreadsheets, CMDB exports, firewall NAT tables, DNS zones, and cloud public IPs, through CSV import or the API.
5. **Turn on automated discovery.** Import nmap scans, including from outside your perimeter, and add orb-agent (open source, Public Preview) for recurring discovery.
6. **Run script 1, "Internet-facing inventory and gaps."** It tells you what's missing. Work the list.

The [Day 30 playbook](playbook/day-30-internet-facing-inventory.md) walks through each step and suggests a week-by-week schedule.

## Principles behind this toolkit

- **Free first.** Everything in the playbook works with free software. NetBox, orb-agent, the NetBox MCP Server, and this kit are open source. Diode, which carries orb-agent's results into NetBox, is free to use under the NetBox Limited Use License (source-available, not open source). The nmap importer path needs no Diode at all. Where a NetBox Labs product can make a step easier, the playbook says so in a note marked "Optional, from NetBox Labs."
- **Inside your boundary.** The memo directs agencies to protect inventories "consistent with their sensitivity." The kit runs anywhere, including air-gapped networks, and its own code makes no outbound calls.
- **Complement, don't replace.** NetBox is not a vulnerability scanner, and it doesn't replace CDM or your existing tools. It is the system of record that ties them together: what exists, who owns it, what's exposed, and what's being done about it.
- **Honest about limits.** The scripts' output reflects what is recorded in NetBox. They draft the memo's deliverables, but your agency's people make the determinations.

## About this toolkit

NetBox Labs, the commercial steward of NetBox, publishes and maintains this toolkit. The written guidance is licensed [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and the code is licensed [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Reuse it, adapt it, and share it with partner agencies and integrators. Contributions and corrections are welcome through [GitHub issues](https://github.com/netboxlabs/nspm-19-toolkit/issues).

This toolkit reflects NetBox Labs' own reading of NSPM-19. We aren't an authority on federal compliance, so where the memo is open to interpretation we say how we've read it. It is guidance, not legal advice or an official interpretation, and using it does not by itself establish compliance with NSPM-19. Your agency's counsel and any implementing guidance from the National Cyber Director take precedence.
