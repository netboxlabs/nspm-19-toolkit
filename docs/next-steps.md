---
description: "How NetBox Labs can help once the deadlines pass, from supported deployments to capabilities that build on the toolkit."
---

# Next steps with NetBox Labs

Everything in this toolkit works with free software, and you can run it that way for as long as it serves you. NetBox is open source and stays that way.

Once the first deadlines pass, the question for many agencies shifts from "can we build the inventory?" to "who keeps it running, upgraded, and audit-ready for years?" When you reach that point, NetBox Labs, the commercial steward of NetBox, can help. Everything you've built carries over: the NSPM-19 fields, tags, scripts, and data all live in NetBox.

## Two ways to run NetBox with NetBox Labs

**NetBox Enterprise** runs on your own infrastructure, inside your boundary. It adds push-button installation, supported upgrades, built-in backup and restore, SSO and LDAP, and 24/7 support for high-priority issues. Its tiers are Professional, Premium, and Air Gap, an appliance tier for disconnected networks. Premium includes multi-node high availability on request. Professional includes access to SOC 3 reports. Premium and Air Gap add SOC 2 reports and penetration test results.

**NetBox Cloud** is NetBox run for you by NetBox Labs: upgrades, security patches, and backups are handled. It has a Free plan and Starter, Professional, and Premium tiers. Some newer capabilities are available only on NetBox Cloud today (listed below). As with any hosted service, confirm that it fits your agency's authorization requirements and the sensitivity of your inventory data (sec. 2(b)) before you load NSPM-19 data.

## Capabilities that build on the toolkit

| Need | Capability | Availability |
| --- | --- | --- |
| Review every discovered change before it reaches the record | **NetBox Assurance** discovers your network, compares it with the record, and flags drift between the live network and the record as deviations to review before the record changes. It also powers 16 commercial discovery integrations, such as AWS VPC IPAM, network controllers, and Tenable Nessus (Preview). Each integration requires a particular plan tier. | Paid add-on on NetBox Cloud Starter and up, and on every NetBox Enterprise tier |
| Changes approved before they take effect, with an audit trail | **NetBox Change Management** holds branch changes for approval before they merge | NetBox Cloud Professional and Premium; every NetBox Enterprise tier |
| End-of-life dates without researching them yourself | **NetBox Data Exchange (NDX)** puts vendor lifecycle dates (end of sale, end of support, end of life) on device types, each linked to its source. Coverage varies by model. | Paid NetBox Cloud plans; NetBox Enterprise paid licenses, except Air Gap |
| Track replacements from purchase to install | **Asset Lifecycle** follows equipment from planning and purchase through shipping and installation | NetBox Cloud Premium; NetBox Enterprise Premium and Air Gap |
| AI agents working with the record | **Platform MCP Server** is a managed MCP server for AI agents. Agents read the platform, and where writes are enabled they write under your team's permissions. Staging agent changes in a branch for review needs Professional and up, with Branching and Change Management. **NetBox Copilot** is an AI assistant inside NetBox that answers questions in plain language. | Platform MCP Server: GA on NetBox Cloud, and included in NetBox Enterprise 2.6.0 and later. Copilot: GA. On NetBox Enterprise, Copilot connects to NetBox Labs' cloud Copilot services. Private Copilot, a paid add-on on NetBox Enterprise Premium, runs those services in your own environment. Copilot doesn't run on Air Gap installs. |
| Lifecycle and version compliance, data quality, change review by AI agents | **NetBox Agents**, including the Lifecycle & Version Compliance Agent | Preview, NetBox Cloud only |
| Policy checks before changes deploy | **NetBox Validation** checks the system of record and planned changes against your policies | Preview, NetBox Cloud only |
| Ready-made capacity, utilization, and lifecycle dashboards | **NetBox Analytics** | NetBox Cloud Professional and up (add-on) |

Customers ask their account team to turn on each Preview capability, and should use Preview capabilities on a non-production instance. Current editions and pricing are on the [NetBox Labs pricing page](https://netboxlabs.com/pricing/).

## Moving from NetBox Community

Your Community database carries over. NetBox Labs Customer Success guides the migration, and can help upgrade an older database first. Share your NetBox version and the plugins you run during scoping.

## Talk to us when you're ready

There's no deadline on this page. When the immediate work is done and you're planning the next few years, [contact NetBox Labs](https://netboxlabs.com/).
