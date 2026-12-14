---
description: "Keep the inventory current after day 30 with scheduled discovery, event rules, and the change log."
---

# Keeping it dynamic

Sec. 2(a)(i) asks for a "dynamically maintained" inventory. A snapshot taken on day 30 stops being accurate on day 31. Here's how to keep the inventory current without heroics.

## The loop

1. **Discover on a schedule.** orb-agent (Public Preview) policies take a cron `schedule`. Daily is a good default for public space. If you use nmap, schedule the scan and the [importer](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/import/nmap_to_netbox.py) together. CISA BOD 23-01 already requires automated asset discovery every 7 days, so a daily run comfortably exceeds it.
2. **Sync after each run.** Schedule script **0. Sync discovered ports** in NetBox to run shortly after discovery. NetBox scripts can repeat on an interval.
3. **Triage what's new.** New, unclassified public addresses come in as `unknown` exposure. The saved filter **NSPM-19: IP addresses with unknown exposure** is the team's daily queue.
4. **Review on a cadence.** Script 1 flags exposure reviews older than your threshold (90 days by default). Owners confirm, then update **Exposure last reviewed**.
5. **Report on a cadence.** Schedule script 6 weekly, so progress is visible without anyone assembling it by hand.

## Close the loop with change processes

Discovery catches what change management missed. Better still, make sure changes land in NetBox to begin with:

- **Firewall and NAT change requests:** require the change ticket to reference the NetBox IP address or service, and to update its exposure and justification fields.
- **New cloud accounts and public IPs:** add a step to your cloud onboarding: declare the range in NetBox and tag it `nspm19-agency-public`.
- **Decommissioning:** set the device or VM status to `decommissioning` or `offline`, and the asset-level scripts (2, 4, 5, and 6) drop it from scope. Release or delete its public addresses too. Script 1 keeps checking every address in declared public space, because an address can stay live after its asset is gone.

!!! abstract "Optional, from NetBox Labs: NetBox Change Management"
    To govern changes to the inventory itself, NetBox Change Management requires approval before a change merges into the record. Changes are staged in a branch with NetBox Branching. Policies set who approves and how many approvals it takes, and reviewers can comment on specific changes. That suits decisions you'll want reviewed, such as an exposure justification or a risk acceptance. It's available on every NetBox Enterprise tier, and on NetBox Cloud Professional and Premium. See the [Change Management documentation](https://netboxlabs.com/docs/changes/).

## Get notified

NetBox **event rules** can call a webhook or run a script when objects change. Useful rules include:

- When an IP address is created with tag `nspm19-discovered`, post to your SOC or network team's chat or ticketing webhook
- When an object is updated and its **Exposure** is `internet-facing` (an event rule condition on the custom field), notify the Action Officer's team

## Every change is on the record

NetBox's change log records who changed what and when, before and after. That serves as evidence for your summaries ("completed actions") and for auditors. The open source NetBox MCP Server can also read the change log, so an authorized assistant can summarize a week's changes on request ([details](authorized-ai.md)).

## When the inventory and the network disagree

Discovery adds what it finds. It doesn't remove addresses or assets that have gone away, or decide that a change was unauthorized. Comparing what's live against what's recorded, and deciding what to do about each difference, is drift management. With free tools, re-import your nmap scans on a schedule: the importer clears ports that have closed, and "Last observed by discovery" stops advancing on addresses where nothing is open any more, so filter for old dates and investigate. (orb-agent's results carry no scan time, so for addresses fed by orb-agent that date records when ports first appeared or last changed.)

!!! abstract "Optional, from NetBox Labs: NetBox Assurance"
    NetBox Assurance does this comparison for you. It discovers your network, compares the results with the record, and flags each difference as a deviation for your team to review before the record changes. It's a paid add-on for NetBox Enterprise and NetBox Cloud. See the [NetBox Assurance documentation](https://netboxlabs.com/docs/assurance/).
