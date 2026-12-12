# Requirements matrix

Each row maps an NSPM-19 agency obligation to the practice that satisfies it, how to do it with free NetBox tooling, and the toolkit component that does the work. Nothing here requires a commercial product.

Kit components live in the [starter kit](https://github.com/netboxlabs/nspm-19-toolkit/tree/main/kit). Script numbers refer to the **NSPM-19 Toolkit** script module.

| Memo | Requirement | Practice | Free NetBox approach | Kit component |
| --- | --- | --- | --- | --- |
| 6(b) | Designate an Action Officer within 15 days | Name an owner for the inventory and the reports, with authority across IT, OT, and cloud | Give the Action Officer's team NetBox accounts and a read-only reporting role | [Day 15 playbook](playbook/day-15-action-officer.md) |
| 2(a)(i) | Dynamically maintained inventory of internet-facing IT and OT, with automated discovery where appropriate | Declare your public address space. Discover against it continuously. Reconcile what you find with what you know. Assign every asset an owner and a system. | Prefixes tagged `nspm19-agency-public`. IPs, devices, VMs, and services carry NSPM-19 custom fields. orb-agent (open source) or nmap feeds discovery. The change log records every update. | Bootstrap; `discovery/agent.yaml`; `import/nmap_to_netbox.py`; scripts 0 and 1 |
| 2(a)(v) | Identify high-impact systems (FIPS 200) within 60 days | Bring your existing FIPS 199 categorizations into the inventory, and categorize anything new | "FIPS 199 impact" and "FISMA system ID" fields on devices and VMs | Script 2 |
| 2(a)(vi) | Risk assessment of each high-impact system within 60 days of the inventory | Assess technical and operational risk and mission impact. Remediate, or implement and document controls. | "Risk rating," "Remediation status," and "Controls" fields, with justifications in the change log | Script 2; [Day 60 playbook](playbook/day-60-high-impact-systems.md) |
| 2(a)(vii) | Parameters for deeper scans of high-impact systems; analyze, validate, and rank findings, within 60 days | Scope scans from the inventory, not from a stale target list. Record results against the asset. | Scan scope by phase. Plain target lists for any scanner. Scan date and validated-findings fields. | Script 4; scanner-targets export template |
| 2(a)(ii) | Comprehensive risk assessment of each internet-facing system within 90 days | Assess every internet-facing system, not only high-impact ones | Same fields, applied to every internet-facing asset | Scripts 1, 3, 6 |
| 2(a)(ii)(A)–(B) | Remediate where feasible; otherwise implement and document controls | Track each item to closure with evidence | "Remediation status" and "Controls" fields; journal entries; change log | Script 6 |
| 2(a)(ii)(C) | Remove internet exposure that is not operationally necessary | Justify every exposure, or remove it. Management interfaces, databases, OT protocols, and legacy services go first. | "Exposure justification" and "Exposure last reviewed" fields; observed ports; Services | Script 3 |
| 2(a)(viii) | Extend the analysis to non-high-impact systems, and complete it within 180 days | A risk-prioritized plan that covers everything | Scan phases 3 and 4 | Script 4 |
| 2(a)(iii) | Prioritized roadmap to remove or replace outdated and end-of-life systems within 12 months | Record lifecycle dates once per model or OS. Rank by exposure, impact, and risk. Set target dates. | "End of life" on device types and platforms (inherited by assets), plus "Replacement target date" | Script 5 |
| 2(a)(iv), 2(a)(ix) | Written summaries through the Action Officer | Generate the numbers from the system of record, so every figure traces to a record | A Markdown report in the memo's four categories, with a marking banner | Script 6 |
| 2(b) | Protect inventories and assessments according to their sensitivity | Treat the inventory as CUI (or higher) where appropriate | Self-host inside your boundary, with SSO, RBAC, change logging, and backups | [Secure deployment](secure-deployment.md) |
| 2(a) (preamble) | Use SI models and SI-enabled tools "as authorized, appropriate, and effective" | Ground authorized AI in accurate inventory data, with least-privilege access | The open source NetBox MCP Server (read-only) and Agent Skills | `ai/` |

## Related federal guidance

Several existing directives and standards line up with these requirements, and the same inventory supports them. Examples include CISA BOD 23-01 (asset visibility), BOD 23-02 (internet-exposed management interfaces), and BOD 26-02 (end-of-support edge devices). See [Related federal guidance](related-guidance.md).
