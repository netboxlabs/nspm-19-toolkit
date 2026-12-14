---
description: "Every NSPM-19 deadline in order, with what the memo asks and how the toolkit helps."
---

# The plan at a glance

NSPM-19 gives each federal civilian agency a series of deadlines over twelve months. This page lays them out in order, as a plan you can work through. Each step names the memo section it comes from, says briefly what we understand that section to require, and shows how the toolkit helps. Each step also links to a playbook page with the full detail.

!!! info "Our reading, not an official interpretation"
    This page reflects NetBox Labs' understanding of the memo. We build infrastructure software and aren't an authority on federal compliance. Where the text is ambiguous, we say so and explain how we've read it. Your Action Officer, your counsel, and any implementing guidance from the National Cyber Director (NCD) take precedence.

## Who it applies to

Section 2 directs "each Federal civilian agency, as defined in section 7(a) of this memorandum." Section 7(a) uses the definition of "agency" in 44 U.S.C. 3502(1), "excepting the military departments." Under sec. 8(b), actions concerning national security systems "shall be carried out consistent with National Security Presidential Memorandum 12" (NSPM-12). Agencies take the sec. 2(a) actions "using SI models and SI-enabled tools as authorized, appropriate, and effective."

This toolkit is aimed at unclassified systems. Don't put classified information in an unclassified NetBox. Whether, and where, national security systems are inventoried for NSPM-19 is a decision for your Action Officer and security officials.

## Get NetBox running

Recommended in the first week
{ .subtitle }

!!! info "Already running NetBox?"
    If your agency already runs NetBox 4.4 or later, skip this step.

**Memo:** no deadline of its own, but sec. 2(b) governs where the inventory may live.

**What it takes.** Every later step depends on a system of record for your inventory.

**How the toolkit helps.** It compares the three ways to run NetBox: self-hosted NetBox Community, NetBox Enterprise, and NetBox Cloud. Community is enough for everything in this toolkit. The page also includes a hardening checklist aimed at sec. 2(b) and a short path to a working instance.

**Optional, from NetBox Labs.** For a fully supported deployment on a disconnected network, including where the inventory is handled as classified information, NetBox Enterprise offers an Air Gap tier.

**Playbook:** [Get NetBox running](playbook/get-netbox-running.md)

## Prepare NetBox for NSPM-19

Recommended before day 15
{ .subtitle }

**Memo:** no deadline of its own. It supports every step from day 30 on.

**What it takes.** NetBox needs a few additions to track what the memo asks for, and the people doing the work need access. Agencies that already run NetBox start here.

**How the toolkit helps.** One command adds the NSPM-19 custom fields, tags, saved filters, and export templates. You then upload the seven NSPM-19 scripts and give each part of the working team suitable roles. Do it alongside the day 15 deliverable, so day 30 isn't spent on setup.

**Playbook:** [Preparing NetBox for NSPM-19](playbook/prepare-netbox.md)

## Day 15: Designate an Action Officer

Due December 26, 2026
{ .subtitle }

**Memo:** sec. 6(b)

**What the memo asks.** The head of the agency designates a senior official as Action Officer and identifies that official to the NCD and NSC/HSC staff. The agency's written summaries go through this person (sec. 2(a)(iv) and 2(a)(ix)).

**How the toolkit helps.** This deliverable doesn't involve NetBox. The playbook page suggests the working team the Action Officer will need, across network, cloud, OT, security operations, and system owners.

??? quote "Memo text: sec. 6(b)"
    "Within 15 days of the date of this memorandum, the heads of agencies with responsibilities under this memorandum shall designate a senior official to serve as that agency's Action Officer and identify that official to the NCD and NSC/HSC staff."

**Playbook:** [Day 15: Designate an Action Officer](playbook/day-15-action-officer.md)

## Day 30: Build the internet-facing inventory

Due January 10, 2027
{ .subtitle }

**Memo:** sec. 2(a)(i)

**What the memo asks.** A "dynamically maintained inventory of internet-facing" IT and OT systems, "using automated discovery methods where appropriate." We read three phrases as central:

- **Dynamically maintained:** the inventory keeps up with change. A one-time spreadsheet won't do.
- **IT and OT:** building systems, industrial controls, and field devices are in scope.
- **Automated discovery:** expected "where appropriate."

The memo doesn't define "internet-facing." We use: reachable from the public internet on at least one address and port. That includes assets behind NAT or a load balancer that publish services, and cloud assets with public endpoints.

**How the toolkit helps.** It works in three steps:

1. **Declare** your public address space as tagged prefixes.
2. **Load** what you already know, then **discover** the rest. The kit's nmap importer loads scans, including scans run from outside your perimeter. orb-agent (open source, Public Preview) adds recurring discovery, and script 0 copies what it finds into the inventory.
3. **Reconcile.** Script 1 lists each address's gaps, such as unclassified exposure, no device or VM link, no FISMA system ID, no owner, no IT or OT designation, no justification, and a missing or stale review.

To keep the inventory current after day 30, see [Keeping it dynamic](keeping-it-dynamic.md).

**Optional, from NetBox Labs.** NetBox Assurance helps keep the inventory actively maintained by flagging drift between the network and the record for review. NetBox Change Management requires approval before changes reach the record.

??? quote "Memo text: sec. 2(a)(i)"
    "within 30 days of the date of this memorandum, identify and create a dynamically maintained inventory of internet-facing information technology (IT) (technology used to acquire, store, process, or transmit information) and operational technology (OT) (programmable systems or devices that interact with the physical environment) systems, using automated discovery methods where appropriate;"

**Playbook:** [Day 30: Internet-facing inventory](playbook/day-30-internet-facing-inventory.md)

## Day 60: Identify high-impact systems

Due February 9, 2027
{ .subtitle }

**Memo:** sec. 2(a)(v)

**What the memo asks.** Identify the high-impact systems in the inventory, as FIPS 200 defines them. Your agency already holds FIPS 199 categorizations in its FISMA system inventory, so we see this step as mostly bringing that knowledge into the same record.

**How the toolkit helps.** It adds "FIPS 199 impact" and "FISMA system ID" fields to devices and VMs. Script 2 lists high-impact assets, internet-facing assets that haven't been categorized, and systems whose components carry different impact levels.

??? quote "Memo text: sec. 2(a)(v)"
    "within 60 days of the date of this memorandum, in creating the inventory required by subsection (a)(i) of this section, identify the high-impact systems, as defined in Federal Information Processing Standards Publication 200, Minimum Security Requirements for Federal Information and Information Systems;"

**Playbook:** [Day 60: High-impact systems](playbook/day-60-high-impact-systems.md)

## Day 60: Deeper scans of high-impact systems

Due February 9, 2027
{ .subtitle }

**Memo:** sec. 2(a)(vii)

**What the memo asks.** Establish parameters for deeper vulnerability scans and artifact analysis of high-impact systems. Then analyze the results, and validate and rank the findings by risk "in the particular context of the affected systems."

**How the toolkit helps.** NetBox doesn't scan, and your existing scanners keep doing that job. The toolkit decides what to scan, and in what order, from a current inventory. Script 4 puts assets into prioritized phases and produces plain target lists that any scanner accepts. Fields for scan date, validated findings, and risk keep the results with the asset, which gives you the system context the memo asks for.

??? quote "Memo text: sec. 2(a)(vii)"
    "within 60 days of the date of this memorandum, drawing upon information gathered through the actions described in subsections (a)(v) and (a)(vi) of this section, establish the parameters for deeper vulnerability scans and analysis of artifacts associated with high-impact systems, and, using such tools, analyze system artifacts and validate and rank findings by the degree of risk the findings raise in the particular context of the affected systems;"

**Playbook:** [Day 60: Deep scan scoping](playbook/day-60-deep-scan-scoping.md)

## Inventory + 60 days: Assess each high-impact system

Due 60 days after the inventory is created
{ .subtitle }

**Memo:** sec. 2(a)(vi)

**What the memo asks.** Do a risk assessment of each high-impact system that accounts for "known technical and operational risks and their potential impacts on the agency's mission." Then remediate where operationally feasible. Where timely remediation isn't feasible, implement and document appropriate controls.

**When it's due.** As we read it, this clock runs from "the creation of the inventory," not from the memo's date. The text refers to "the inventory described in subsection (v)," which in turn points to the (a)(i) inventory. If you finish the inventory on day 30, plan to finish these assessments by about day 90. Confirm this reading with your counsel.

**How the toolkit helps.** It records "Risk rating," "Remediation status," and "Controls" on each asset. Journal entries hold the detailed assessment notes, and the change log records who decided what, and when.

??? quote "Memo text: sec. 2(a)(vi)"
    "within 60 days of the creation of the inventory described in subsection (v) of this memorandum, conduct a risk assessment of each high-impact system identified under subsection (a)(v) of this section, accounting for known technical and operational risks and their potential impacts on the agency's mission;

    (A) where operationally feasible, remediate any vulnerabilities identified through subsection (a)(ii) of this section; and

    (B) where timely remediation is not operationally feasible, implement and document appropriate controls;"

**Playbook:** [Day 60: High-impact systems, "Assess"](playbook/day-60-high-impact-systems.md#assess-sec-2avi)

## Day 90: Assess every internet-facing system, then act on risk

Due March 11, 2027
{ .subtitle }

**Memo:** sec. 2(a)(ii)

**What the memo asks.** Do a comprehensive risk assessment of each system in the (a)(i) inventory. Then, "on a risk-prioritized timeline," do three things:

- **(A)** remediate where feasible
- **(B)** document controls where it isn't
- **(C)** remove internet exposure that isn't operationally necessary

We read the 90-day deadline as applying to the assessment. The three actions follow on a risk-prioritized timeline, so start with the highest risks.

**How the toolkit helps.** The same risk and remediation fields now cover every internet-facing asset. Script 3 flags exposure to remove or justify first, in the spirit of CISA BOD 23-02:

- management interfaces on network devices
- remote administration
- databases
- container control planes
- OT protocols
- cleartext services
- anything exposed with no documented justification

Script 6 shows how much of the population has been assessed.

??? quote "Memo text: sec. 2(a)(ii)"
    "within 90 days of the date of this memorandum, conduct a comprehensive risk assessment of each system identified through subsection (a)(i) of this section, and, on a risk-prioritized timeline:

    (A) where operationally feasible, remediate any vulnerabilities identified through this subsection;

    (B) where timely remediation is not operationally feasible, implement and document appropriate controls; and

    (C) remove any internet exposure that is not operationally necessary;"

**Playbook:** [Day 90: Risk and exposure](playbook/day-90-risk-and-exposure.md)

## Day 180: Extend the analysis to everything else

Due June 9, 2027
{ .subtitle }

**Memo:** sec. 2(a)(viii)

**What the memo asks.** Establish and begin implementing a risk-prioritized plan to extend the deeper vulnerability analysis to non-high-impact systems, and complete that analysis within 180 days.

**How the toolkit helps.** Script 4 already sorts non-high-impact assets into phase 3 (internet-facing) and phase 4 (everything else), in risk order. Run it once with CSV output, split the rows into monthly batches by site or system, and write that down as the plan, ideally by about day 90. New assets land in the right phase as soon as they're classified, so the plan stays complete without anyone rebuilding the target list.

??? quote "Memo text: sec. 2(a)(viii)"
    "establish and begin implementing a risk-prioritized plan to extend the vulnerability analysis described in subsection (a)(vii) of this section to non-high-impact systems, and complete that analysis within 180 days of the date of this memorandum; and"

**Playbook:** [Day 180: Everything else](playbook/day-180-non-high-impact.md)

## Month 12: Remove or replace end-of-life systems

Due no later than December 11, 2027
{ .subtitle }

**Memo:** sec. 2(a)(iii)

**What the memo asks.** Establish a prioritized roadmap so that outdated or end-of-life systems are removed or replaced "as rapidly as practicable, subject to the availability of appropriations, but no later than 12 months" from the memo's date. Start early, because replacement needs procurement, and procurement needs lead time.

**How the toolkit helps.** You record end-of-life dates once, on device types and platforms, and every asset inherits them. Script 5 ranks affected assets by exposure, impact, and risk. It flags assets that have no replacement target date, or a target date past December 11, 2027, and it lists important assets that have no lifecycle date at all.

??? quote "Memo text: sec. 2(a)(iii)"
    "establish a prioritized roadmap to ensure that outdated or end-of-life systems are removed or replaced as rapidly as practicable, subject to the availability of appropriations, but no later than 12 months from the date of this memorandum;"

**Playbook:** [Month 12: End-of-life roadmap](playbook/month-12-eol-roadmap.md)

## Ongoing: Report through the Action Officer

**Memo:** sec. 2(a)(iv) and 2(a)(ix)

**What the memo asks.** Two written summaries go to the NCD and NSC/HSC staff through the Action Officer. The memo doesn't give fixed dates for either, so watch for NCD guidance on format and timing.

- **Sec. 2(a)(iv):** findings, completed actions, and planned remediation milestones
- **Sec. 2(a)(ix):** inventory coverage and gaps, risk-assessment results, newly identified and validated vulnerabilities, and completed or planned corrective actions

**How the toolkit helps.** Script 6 drafts a Markdown report organized by the four sec. 2(a)(ix) categories, with a marking banner. Every figure comes from the system of record, so each one traces back to a record. Your team adds the narrative and makes the determinations.

??? quote "Memo text: sec. 2(a)(iv) and 2(a)(ix)"
    Sec. 2(a)(iv): "deliver to the National Cyber Director (NCD) and the National Security Council (NSC)/Homeland Security Council (HSC) staff, through the Action Officer identified in accordance with section 6(b) of this memorandum, a written summary of its findings, completed actions, and planned remediation milestones;"

    Sec. 2(a)(ix): "deliver to the NCD and the NSC/HSC staff, through its Action Officer, a written summary of its inventory coverage and gaps, risk-assessment results, newly identified and validated vulnerabilities, and completed or planned corrective actions."

**Playbook:** [Reporting to the NCD](playbook/reporting.md)

## Throughout: Protect the inventory

**Memo:** sec. 2(b)

**What the memo asks.** Inventories and assessments are "handled and protected consistent with their sensitivity," including as CUI or classified information where appropriate.

**How the toolkit helps.** Everything in the toolkit runs inside your authorization boundary, including on disconnected networks, and the kit's own code makes no outbound calls. The hardening checklist in [Get NetBox running](playbook/get-netbox-running.md#hardening-checklist) covers network placement, SSO, roles, change logging, backups, and marking.

??? quote "Memo text: sec. 2(b)"
    "Inventories and assessments under this section shall be handled and protected consistent with their sensitivity, including as controlled unclassified information or classified information where appropriate."

## Throughout: Use authorized AI

**Memo:** sec. 2(a)

**What the memo asks.** The sec. 2(a) actions are taken "using SI models and SI-enabled tools as authorized, appropriate, and effective." The memo expands "SI" as "Super Intelligence" (sec. 1), but it doesn't say which tools qualify. We take it to include the AI models and tools your agency has authorized. As we read it, the qualifier "as authorized, appropriate, and effective" leaves the choice of tools to your agency.

**How the toolkit helps.** The open source NetBox MCP Server gives an authorized AI assistant read-only access to the inventory. The kit includes prompts mapped to each memo task. See [Putting authorized AI to work](authorized-ai.md).

## Other sections, for context

Sections 3 through 5 assign work mainly to the NCD, DHS and CISA, the Assistant to the President and Homeland Security Advisor, and other officials. That work covers:

- critical infrastructure collaboration and outreach
- funding conditions
- a plan for "replacing or securing through a Zero Trust architecture IT and OT systems that cannot be adequately secured through conventional patching or other practicable mitigations" (sec. 3(d))
- incident reporting and response playbooks (sec. 4)
- enforcement discretion for good-faith reporting (sec. 5)

An agency's inventory and end-of-life data will likely inform several of these efforts, especially sec. 3(d).

For how this work lines up with existing CISA directives and NIST standards, see [Related federal guidance](related-guidance.md).

## Terms used in this guide

- **Action Officer:** the senior official each agency designates under sec. 6(b). The agency's summaries go through them.
- **BOD:** a CISA Binding Operational Directive.
- **CDM:** CISA's Continuous Diagnostics and Mitigation program.
- **CUI:** controlled unclassified information.
- **Diode:** NetBox Labs' ingestion service. It carries orb-agent's discovery results into NetBox. It's free to use under the NetBox Limited Use License.
- **FIPS 199 / FIPS 200:** the NIST standards for categorizing federal information systems (low, moderate, or high impact) and their minimum security requirements.
- **FISMA system:** an information system in your agency's FISMA inventory, with its own authorization boundary.
- **ISSO:** information system security officer.
- **MCP:** Model Context Protocol, an open standard for connecting AI assistants to tools and data, such as NetBox.
- **NCD:** the National Cyber Director.
- **NSC/HSC:** the National Security Council and Homeland Security Council.
- **orb-agent:** NetBox Labs' open source discovery agent (Public Preview).
- **SI:** "Super Intelligence," the memo's term for advanced AI (sec. 1).
- **SOC:** security operations center. SOC 2 and SOC 3 reports are different: independent audit reports on a service provider's controls.
