---
description: "Draft the written summaries your Action Officer sends to the National Cyber Director and NSC/HSC staff."
---

# Reporting to the NCD

**Deliverables:** written summaries to the National Cyber Director and NSC/HSC staff, through the Action Officer (sec. 2(a)(iv) and 2(a)(ix))

The memo asks for two summaries without fixed dates:

- **Sec. 2(a)(iv):** "a written summary of its findings, completed actions, and planned remediation milestones"
- **Sec. 2(a)(ix):** "a written summary of its inventory coverage and gaps, risk-assessment results, newly identified and validated vulnerabilities, and completed or planned corrective actions"

Watch for guidance from the NCD on format and timing. Until it arrives, drafts built from the system of record let every figure trace back to a record.

## Generate the draft

Run script **6. Status summary for the Action Officer**. It produces a Markdown report with four sections that follow sec. 2(a)(ix):

1. **Inventory coverage and gaps:** declared public space, addresses in scope, internet-facing addresses and assets, the IT/OT split, and open gaps by type
2. **Risk-assessment results:** risk-rating distribution for internet-facing and high-impact assets
3. **Validated vulnerabilities:** open validated critical and high findings, and scan coverage
4. **Completed and planned corrective actions:** remediation status counts, end-of-life roadmap measures, and the next replacement milestones

Set the **Marking** field to the banner your CUI program requires. The script prints it at the top and bottom. The default is a reminder that it's a draft.

## Make it yours

The output is a starting point. Before it goes to the Action Officer:

- Add narrative: what you found, what surprised you, and what you need (people, funding, authorities)
- Have each system owner check their numbers
- Apply your agency's marking and handling (sec. 2(b))
- Convert to the format your agency uses. Markdown converts cleanly to Word or PDF with tools like pandoc.

## Keep a history

Schedule script 6 to run weekly. NetBox keeps each run's output with its job record, subject to your job retention setting. Download each week's report as well, so you have a permanent, dated record of progress.

**Back to:** [Overview](../index.md)
