# Day 30: Internet-facing inventory

**Deadline:** January 10, 2027 (sec. 2(a)(i))

> "identify and create a dynamically maintained inventory of internet-facing information technology (IT) [...] and operational technology (OT) [...] systems, using automated discovery methods where appropriate"

This is the requirement everything else builds on. The approach has two halves. Work from what you **know** (registered address space, records, configurations) and what you **observe** (discovery), then reconcile them until every internet-facing address has an owner, a system, and a reason to be exposed.

## Step 1: Declare your public address space

In NetBox, create a prefix for every block of public address space your agency holds: ARIN or other registry allocations, provider-assigned blocks, and cloud elastic or reserved IP ranges. Tag each one **`nspm19-agency-public`**.

These prefixes define "in scope." The inventory report checks every address inside them, and discovery scans them.

!!! tip "Finding all of your space"
    Start with your registry records and your ISP contracts. Add cloud provider consoles, since every account can hold public IPs. Then check the address space in your Cyber Hygiene vulnerability scanning reports, if your agency is enrolled in that CISA service. Expect to find blocks that no one remembers.

## Step 2: Load what you already know

Every source you trust saves discovery and reconciliation time later:

| Source | What it gives you | How to load |
| --- | --- | --- |
| Firewall and load-balancer NAT and VIP tables | Public address to internal host mappings | CSV import (IP addresses) |
| Public DNS zones | Hostnames for public addresses | CSV import into `dns_name` |
| CMDB and asset spreadsheets | Devices, owners, and systems | CSV import (devices, VMs) |
| Cloud provider inventories | Public IPs, instances, and load balancers | CSV import, or your cloud's export |
| FISMA system inventory | System IDs and FIPS 199 categorizations | Fill in "FISMA system ID" and "FIPS 199 impact" |

NetBox's bulk import accepts CSV, JSON, and YAML in the web UI (**Import** on any list view), and the REST API handles larger loads. For each internet-facing address, set **Exposure** to `internet-facing`, link it to its device or VM, and record the **FISMA system ID**.

Include OT. Building automation, industrial controls, and field gateways with any remote path count, so mark them **IT or OT** = `OT`.

## Step 3: Turn on automated discovery

The memo calls for "automated discovery methods where appropriate." There are two free options, and many agencies will use both: orb-agent for recurring discovery inside the boundary, and nmap from an external vantage point for the outside-in view.

### Option A: orb-agent (recurring)

[orb-agent](https://github.com/netboxlabs/orb-agent) is open source (Apache 2.0, Public Preview). It runs scheduled nmap-based network discovery and sends results to NetBox through Diode, which is free to use under the NetBox Limited Use License. Because orb-agent is in Preview, keep Option B ready as a fallback for the day-30 deadline. Set it up as follows:

1. Deploy Diode and its NetBox plugin ([kit/deploy](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/deploy/README.md)).
2. Edit [`kit/discovery/agent.yaml`](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/discovery/agent.yaml). Replace the example ranges with your public prefixes, and run it with `dry_run: true` first.
3. Run the agent inside your boundary, next to Diode, with a TLS (`grpcs://`) target. Keep in mind that an agent inside your network sees what is reachable *from inside*. For what the internet can reach, add Option B from an external vantage point.
4. In NetBox, schedule script **0. Sync discovered ports** to run after each discovery run. It copies the open ports orb-agent found into the inventory and flags new, unclassified public addresses for review.

### Option B: nmap, including from outside the perimeter

Run nmap from an authorized vantage point outside your perimeter, such as a small cloud VM your agency controls, to see what the internet sees. Then carry the XML back inside your boundary and import it. Nothing needs to reach into your network. The same importer loads scans you already run internally.

```bash
nmap -sS -Pn --top-ports 1000 -oX scan-tcp.xml -iL agency-public-ranges.txt
nmap -sU -Pn -p 69,161,623,47808 -oX scan-udp.xml -iL agency-public-ranges.txt   # SNMP, TFTP, IPMI, BACnet
python3 kit/import/nmap_to_netbox.py scan-tcp.xml scan-udp.xml --dry-run
python3 kit/import/nmap_to_netbox.py scan-tcp.xml scan-udp.xml
```

The importer creates missing addresses only when something is open. With `-Pn`, nmap reports every address as up. It records open ports and the scan date, clears ports that have since closed, and flags unclassified addresses as `unknown`. It never overwrites a classification someone already made.

!!! warning "Scan only what you're authorized to scan"
    Scan only address space your agency owns and has authorized you to scan. Coordinate scan windows with your SOC, and use gentle timing and explicit port lists on ranges that hold OT.

## Step 4: Reconcile

Run script **1. Internet-facing inventory and gaps**. It checks every address in declared public space, every address marked internet-facing, and the primary address of every internet-facing device or VM, and it reports gaps:

| Gap | What to do |
| --- | --- |
| exposure not classified / exposure unknown | Decide: internet-facing or internal. Discovery found something answering here. |
| not linked to a device or VM | Find the asset and link the address to its interface |
| no system ID | Assign it to a FISMA system, and find its owner |
| IT/OT not set | Set it on the device or VM |
| no exposure justification | Record why exposure is operationally necessary, or mark it for removal (day 90) |
| exposure never reviewed / stale exposure review | Have the owner confirm, then set "Exposure last reviewed" |
| outside declared public space | Common for cloud. Add the range to your declared space, or confirm it's a one-off. |

Use the saved filter **NSPM-19: IP addresses with unknown exposure** as the team's work queue. Bulk edit sets fields on many addresses at once.

## Step 5: Snapshot and keep it current

At day 30, export the inventory (the **NSPM-19 internet-facing inventory (CSV)** export template, with the internet-facing filter applied) and record the date. On our reading, the sec. 2(a)(vi) clock runs from inventory creation; confirm with your counsel. Then keep the inventory dynamic. See [Keeping it dynamic](../keeping-it-dynamic.md).

## Completion criteria

- [ ] All public address space is declared and tagged
- [ ] Discovery runs on a schedule (or recurring nmap scans are imported)
- [ ] Every in-scope address is classified, and every internet-facing one has an owner and a system
- [ ] Report 1's gap list is empty or has a dated plan
- [ ] The inventory creation date is recorded

**Next:** [Day 60: High-impact systems](day-60-high-impact-systems.md)
