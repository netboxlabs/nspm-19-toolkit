# Putting authorized AI to work

NSPM-19 expects agencies to take the sec. 2(a) actions "using SI models and SI-enabled tools as authorized, appropriate, and effective." As we read it, the qualifier leaves the choice of tools, and whether to use them for a given task, to your agency. Nothing in this toolkit requires AI. Whatever models your agency authorizes, they can only reason about infrastructure they can see. Give them an accurate, structured inventory, and they can triage gaps, review exposure, and draft reports alongside your team. Without one, they guess.

## The open source NetBox MCP Server

The [NetBox MCP Server](https://github.com/netboxlabs/netbox-mcp-server) is free and open source (Apache 2.0), and NetBox Labs maintains it. It speaks the [Model Context Protocol](https://modelcontextprotocol.io/), so any MCP-capable AI client can use it. It is **read-only** by design. Its tools:

- get objects by type and filter, or one object by ID
- search across objects
- read the change log (audit trail)
- find available address space within a prefix

It works with NetBox Community, NetBox Enterprise, and NetBox Cloud.

### Set it up safely

1. Create a dedicated NetBox user for the assistant, with **view-only permissions** limited to what it needs. Create a token for that user.
2. Run the server alongside your authorized AI client: `uvx netbox-mcp-server`, with `NETBOX_URL` and `NETBOX_TOKEN` set.
3. Register it with the client. [`kit/ai/mcp.json.example`](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/ai/mcp.json.example) shows the common format.

!!! warning "Data handling (sec. 2(b))"
    Anything the assistant reads leaves NetBox and goes to the model. Before you connect one, confirm that the model, and wherever it is hosted, is authorized for the sensitivity of your inventory data. A self-hosted or agency-authorized model endpoint keeps the data inside your boundary. Scope the token to the least data the task needs.

## Prompts mapped to the memo

| Memo | Try asking |
| --- | --- |
| 2(a)(i) | "List every IP address where nspm19_exposure is internet-facing or unknown. Group them by nspm19_system_id, and flag any that aren't assigned to a device or VM." |
| 2(a)(i) | "Which IP addresses tagged nspm19-discovered have no nspm19_exposure? For each, what else is in the same /24?" |
| 2(a)(ii)(C) | "Find internet-facing IP addresses whose nspm19_observed_ports include tcp/23, tcp/3389, tcp/445, tcp/502, or udp/161. Show the device, its role, and the exposure justification." |
| 2(a)(v) | "Which internet-facing devices and VMs have no nspm19_fips199_impact? Suggest which look high-impact from their names, roles, and system IDs, and say why. I'll decide." |
| 2(a)(iii) | "List devices whose device type or platform has an nspm19_eol_date before 2027-12-11, sorted by date, with exposure and replacement target." |
| 2(a)(ix) | "Using the change log, summarize the last 7 days of changes to NSPM-19 fields. Who changed exposure or remediation status, and on which assets?" |

Treat the answers as leads, not findings. Verify against NetBox before you act on an answer or report it. The memo's own words are "authorized, appropriate, and effective."

## Agent Skills

[NetBox Agent Skills](https://github.com/netboxlabs/skills) (Apache 2.0) are open source instructions that teach AI agents NetBox's data model, API, and common workflows. They help agents query correctly the first time.

## When you want more

For commercial AI capabilities, such as agents that propose changes for human review, see [Next steps with NetBox Labs](next-steps.md).
