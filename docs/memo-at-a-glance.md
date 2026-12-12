# The memo at a glance

This page summarizes the parts of NSPM-19 that put obligations on each federal civilian agency. Quotations are verbatim from the [official text](https://www.whitehouse.gov/presidential-actions/2026/12/national-security-presidential-memorandum-nspm-19/). Read the full memo, and follow your agency's counsel and any implementing guidance where they differ from this summary.

## Who it applies to

Section 2 applies to "each Federal civilian agency, as defined in section 7(a)," which gives "agency" "the meaning given to it in 44 U.S.C. 3502(1), excepting the military departments." Under sec. 8(b), actions concerning national security systems "shall be carried out consistent with National Security Presidential Memorandum 12 of June 12, 2026 (National Policy for the Cybersecurity of National Security Systems)."

Agencies take the actions "using SI models and SI-enabled tools as authorized, appropriate, and effective" (sec. 2(a)). See [Putting authorized AI to work](authorized-ai.md).

## Agency obligations

### Action Officer: within 15 days (sec. 6(b))

> "Within 15 days of the date of this memorandum, the heads of agencies with responsibilities under this memorandum shall designate a senior official to serve as that agency's Action Officer and identify that official to the NCD and NSC/HSC staff."

### Internet-facing inventory: within 30 days (sec. 2(a)(i))

> "within 30 days of the date of this memorandum, identify and create a dynamically maintained inventory of internet-facing information technology (IT) (technology used to acquire, store, process, or transmit information) and operational technology (OT) (programmable systems or devices that interact with the physical environment) systems, using automated discovery methods where appropriate;"

Three phrases deserve attention. **Dynamically maintained** means the inventory has to keep up with change, not be a one-time spreadsheet. **IT and OT** means building systems, industrial controls, and field devices are in scope. **Automated discovery** is expected "where appropriate."

### Risk assessment and remediation: within 90 days (sec. 2(a)(ii))

> "within 90 days of the date of this memorandum, conduct a comprehensive risk assessment of each system identified through subsection (a)(i) of this section, and, on a risk-prioritized timeline:
>
> (A) where operationally feasible, remediate any vulnerabilities identified through this subsection;
>
> (B) where timely remediation is not operationally feasible, implement and document appropriate controls; and
>
> (C) remove any internet exposure that is not operationally necessary;"

### End-of-life roadmap: within 12 months (sec. 2(a)(iii))

> "establish a prioritized roadmap to ensure that outdated or end-of-life systems are removed or replaced as rapidly as practicable, subject to the availability of appropriations, but no later than 12 months from the date of this memorandum;"

### Written summary of findings (sec. 2(a)(iv))

> "deliver to the National Cyber Director (NCD) and the National Security Council (NSC)/Homeland Security Council (HSC) staff, through the Action Officer identified in accordance with section 6(b) of this memorandum, a written summary of its findings, completed actions, and planned remediation milestones;"

### High-impact systems: within 60 days (sec. 2(a)(v))

> "within 60 days of the date of this memorandum, in creating the inventory required by subsection (a)(i) of this section, identify the high-impact systems, as defined in Federal Information Processing Standards Publication 200, Minimum Security Requirements for Federal Information and Information Systems;"

### High-impact risk assessment: within 60 days of the inventory (sec. 2(a)(vi))

> "within 60 days of the creation of the inventory described in subsection (v) of this memorandum, conduct a risk assessment of each high-impact system identified under subsection (a)(v) of this section, accounting for known technical and operational risks and their potential impacts on the agency's mission;
>
> (A) where operationally feasible, remediate any vulnerabilities identified through subsection (a)(ii) of this section; and
>
> (B) where timely remediation is not operationally feasible, implement and document appropriate controls;"

!!! warning "Read this clock carefully"
    This 60-day clock runs from "the creation of the inventory," not from the memo's date. The text refers to "the inventory described in subsection (v)," and subsection (v) in turn refers to the inventory under (a)(i). The earlier you complete the inventory, the earlier this clock starts. Confirm the interpretation with your counsel.

### Deeper vulnerability scans of high-impact systems: within 60 days (sec. 2(a)(vii))

> "within 60 days of the date of this memorandum, drawing upon information gathered through the actions described in subsections (a)(v) and (a)(vi) of this section, establish the parameters for deeper vulnerability scans and analysis of artifacts associated with high-impact systems, and, using such tools, analyze system artifacts and validate and rank findings by the degree of risk the findings raise in the particular context of the affected systems;"

### Everything else: within 180 days (sec. 2(a)(viii))

> "establish and begin implementing a risk-prioritized plan to extend the vulnerability analysis described in subsection (a)(vii) of this section to non-high-impact systems, and complete that analysis within 180 days of the date of this memorandum; and"

### Written summary of coverage and results (sec. 2(a)(ix))

> "deliver to the NCD and the NSC/HSC staff, through its Action Officer, a written summary of its inventory coverage and gaps, risk-assessment results, newly identified and validated vulnerabilities, and completed or planned corrective actions."

### Protect what you build (sec. 2(b))

> "Inventories and assessments under this section shall be handled and protected consistent with their sensitivity, including as controlled unclassified information or classified information where appropriate."

## Other sections, for context

Sections 3 through 5 assign work mainly to the National Cyber Director, DHS and CISA, the Assistant to the President for Homeland Security, and other officials. That work covers critical infrastructure collaboration and outreach, funding conditions, a plan for "replacing or securing through a Zero Trust architecture IT and OT systems that cannot be adequately secured through conventional patching" (sec. 3(d)), incident reporting and response playbooks (sec. 4), and enforcement discretion for good-faith reporting (sec. 5). An agency's inventory and end-of-life data will likely inform several of these efforts, especially sec. 3(d).

## Definitions the memo doesn't supply

The memo doesn't define "internet-facing," "system," or "SI." This toolkit uses working definitions you can adapt:

- **Internet-facing:** reachable from the public internet on at least one address and port. That includes assets behind NAT or a load balancer whose services are published to the internet, and assets in commercial cloud with public endpoints.
- **System:** the information system as your agency already defines it for FISMA purposes (its authorization boundary). The kit links each device, VM, address, and service to a system through the "FISMA system ID" field.
