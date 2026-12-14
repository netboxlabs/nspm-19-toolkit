---
description: "Declare your public address space, find what answers on it, and give every internet-facing address an asset, a system, and an owner."
---

# Day 30: Internet-facing inventory

**Deadline:** January 10, 2027 (sec. 2(a)(i))

> identify and create a dynamically maintained inventory of internet-facing information technology (IT) [...] and operational technology (OT) [...] systems, using automated discovery methods where appropriate

This is the requirement everything else builds on. The approach has two halves. Work from what you **know** (registered address space, records, configurations) and what you **observe** (discovery), then reconcile them until every internet-facing address has a system, an owner, and a reason to be exposed.

## What you're building

The memo asks for an inventory of internet-facing "systems." In this toolkit, the inventory is built in three layers:

- **Addresses:** the public IP addresses the internet can reach. This is where discovery starts, and where exposure is classified.
- **Devices and VMs:** the assets that answer on those addresses. Link each address to one.
- **Systems:** the FISMA information systems those assets belong to, recorded in the "FISMA system ID" field on each device or VM. These are the "systems" in the memo's language, as we read it.

A device or VM counts as internet-facing in every report if it, or any of its addresses, is marked internet-facing.

**What "done" looks like at day 30, on our reading.** The memo asks agencies to "identify and create" the inventory within 30 days. It doesn't ask for the inventory to be delivered to anyone at day 30. The written summaries go through the Action Officer under sec. 2(a)(iv) and 2(a)(ix), with no fixed date yet. Your Action Officer decides what to show and when. Aim to have a working, dynamically maintained inventory and a dated snapshot of it (Step 5).

## A suggested 30-day schedule

The window includes the winter holidays. Day 15 (December 26, 2026) falls on a Saturday, and day 30 (January 10, 2027) falls on a Sunday. Ask your Action Officer how your agency is treating those dates.

| Days | Work |
| --- | --- |
| 1–7 | Get NetBox running and prepare it for NSPM-19. Name the working team. Declare your public address space (Step 1). |
| 8–14 | Load what you already know (Step 2). Run your first external nmap scan and import it (Step 3). |
| 15–21 | Reconcile with script 1 (Step 4): classify exposure, link addresses to assets, and assign systems and owners. Start recurring discovery. |
| 22–30 | Close the remaining gaps, or give each one a dated plan. Take the day-30 snapshot (Step 5). |

## Step 1: Declare your public address space

In NetBox, create a prefix for every block of public address space your agency holds:

- registry allocations (ARIN or another registry)
- provider-assigned blocks
- cloud elastic or reserved IP ranges that are allocated to your agency

Tag each one **`nspm19-agency-public`**.

These prefixes define "in scope." Script 1 checks every address inside them, and discovery scans them.

!!! tip "Finding all of your space"
    Start with your registry records and your ISP contracts. Add cloud provider consoles, since every account can hold public IPs. Then check the address space in your Cyber Hygiene vulnerability scanning reports, if your agency is enrolled in that CISA service. Expect to find blocks that no one remembers.

### Internet-facing assets outside your address space

Some internet-facing systems use addresses that aren't yours to declare, such as individual public IPs in a cloud provider's space. Record each public address as an IP address in NetBox and mark it internet-facing. Script 1 includes it and notes that it sits "outside declared public space." Put the hostname in the address's DNS name.

Services that a contractor or SaaS provider runs for you raise a harder question: whose inventory they belong in. We don't have a definitive answer. Raise them with your Action Officer, and record any that your agency decides to include.

## Step 2: Load what you already know

Every source you trust saves discovery and reconciliation time later:

| Source | What it gives you | How to load |
| --- | --- | --- |
| Firewall and load-balancer NAT and VIP tables | Public address to internal host mappings | See [Public addresses that NAT to an internal host](#public-addresses-that-nat-to-an-internal-host) |
| Public DNS zones | Hostnames for public addresses | CSV import into `dns_name` |
| CMDB and asset spreadsheets | Devices, owners, and systems | CSV import (devices, VMs) |
| Cloud provider inventories | Public IPs, instances, and load balancers | CSV import, or your cloud's export |
| FISMA system inventory | System IDs and FIPS 199 categorizations | Fill in "FISMA system ID" and "FIPS 199 impact" |

NetBox's bulk import accepts CSV, JSON, and YAML in the web UI (**Import** on any list view), and the REST API handles larger loads.

For each internet-facing address:

- set **Exposure** to `internet-facing`
- link it to its device or VM
- record the **FISMA system ID** on that device or VM. The later scripts read it there.
- record who is responsible for it in NetBox's **Owner** field, on the address or on its device or VM

The Owner field needs NetBox 4.5 or later. On NetBox 4.4, assign a contact with a role such as "System owner" to each device or VM instead. Script 1 checks for an owner only on 4.5 and later.

Include OT. Building automation, industrial controls, and field gateways with any remote path count, so set **IT or OT** to `OT` on those devices.

### CSV columns for the NSPM-19 fields

In a CSV import, each custom field is a column named `cf_` plus the field name. For example, this creates an address with its NSPM-19 fields:

```csv
address,status,dns_name,cf_nspm19_exposure,cf_nspm19_exposure_justification,cf_nspm19_exposure_reviewed
203.0.113.10/24,active,www.example.gov,internet-facing,Public website,2026-12-12
```

Choice fields take the lowercase value, such as `internet-facing` or `ot`, not the label shown in the web UI.

To update existing objects, include an `id` column with each object's NetBox ID. For example, use `id,cf_nspm19_system_id,cf_nspm19_it_ot,cf_nspm19_fips199_impact` on the device import page. The [kit README](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/README.md#what-the-bootstrap-adds) lists every field.

### Public addresses that NAT to an internal host

A public address on a firewall or load balancer often fronts a host with an internal address. Model it in one of two ways:

- **NAT link (preferred).** Create the public address, then set its **NAT (inside)** to the internal host's address. Use the address's edit form or the REST API (`nat_inside`). CSV import doesn't set this field. The toolkit treats the public address as belonging to the internal host's device or VM.
- **Direct assignment.** Assign the public address to an interface on the host itself. This works with CSV import, but it no longer shows where the address actually lives.

## Step 3: Turn on automated discovery

The memo calls for "automated discovery methods where appropriate." There are two free options, and many agencies will use both. Option A is the fastest way to meet the day-30 deadline, and it gives you the outside-in view. Option B adds recurring discovery inside the boundary, but it has more to set up.

### Option A: nmap and the kit's importer

Run nmap from an authorized vantage point outside your perimeter, such as a small cloud VM your agency controls, to see what the internet sees. Then carry the XML back inside your boundary and import it. Nothing needs to reach into your network. The same importer loads scans you already run internally.

To build the ranges file, filter the prefix list in NetBox by the tag `nspm19-agency-public`. Then choose **Export > NSPM-19 scan ranges (one prefix per line)**, and save the file as `agency-public-ranges.txt`.

The importer reads `NETBOX_URL` and `NETBOX_TOKEN` from the environment, as the bootstrap does. Use the dedicated discovery token from [Preparing NetBox for NSPM-19](prepare-netbox.md#5-set-up-access), not the administrator token.

```bash
sudo nmap -sS -Pn --top-ports 1000 -oX scan-tcp.xml -iL agency-public-ranges.txt
sudo nmap -sU -Pn -p 69,161,623,47808 -oX scan-udp.xml -iL agency-public-ranges.txt   # TFTP, SNMP, IPMI, BACnet
python3 kit/import/nmap_to_netbox.py scan-tcp.xml scan-udp.xml --dry-run
python3 kit/import/nmap_to_netbox.py scan-tcp.xml scan-udp.xml
```

A few things to know:

- **Privileges and timing.** `-sS` and `-sU` need root. Without root, use `-sT` for TCP. Large ranges take hours, so agree on timing and rate limits with your SOC.
- **IPv6.** Scan IPv6 separately with `-6`, against a list of specific addresses. A whole IPv6 prefix is too large to sweep.
- **UDP.** The importer records only ports nmap reports as `open`. UDP services that don't reply show up as `open|filtered` and aren't recorded, so a quiet UDP result doesn't prove the port is closed.
- **VRFs.** The importer matches and creates addresses in the global table. If your public addresses live in a VRF, pass `--vrf-id`.

What the importer does:

- Creates an address only when it has open ports. With `-Pn`, nmap reports every address as up, so this keeps empty addresses out of the inventory.
- Records open ports and the scan date, and clears ports that have since closed.
- Sets exposure to `unknown` on addresses it creates, and on existing addresses that have open ports, no exposure, and no interface assignment.
- Never overwrites a classification someone already made.

!!! warning "Scan only what you're authorized to scan"
    Scan only address space your agency owns and has authorized you to scan. Coordinate scan windows with your SOC, and use gentle timing and explicit port lists on ranges that hold OT.

### Option B: orb-agent (recurring, inside the boundary)

[orb-agent](https://github.com/netboxlabs/orb-agent) is open source (Apache 2.0, Public Preview). It runs scheduled nmap-based network discovery and sends results to NetBox through Diode, which is free to use under the NetBox Limited Use License. Setting up Diode and its NetBox plugin takes longer than Option A, so many agencies will start with Option A for day 30 and add orb-agent afterward.

1. Deploy Diode and its NetBox plugin ([kit/deploy](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/deploy/README.md)).
2. Edit [`kit/discovery/agent.yaml`](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/discovery/agent.yaml). Replace the example ranges with your public prefixes, and run it with `dry_run: true` first.
3. Run the agent inside your boundary, next to Diode, with a TLS (`grpcs://`) target. An agent inside your network sees what is reachable *from inside*. For what the internet can reach, keep running Option A from an external vantage point.
4. In NetBox, schedule script **0. Sync discovered ports** to run after each discovery run. Check **Commit changes** when you schedule it, or it changes nothing.

Script 0 reads the scan results that orb-agent writes into each address's comments. That's why `agent.yaml` keeps scan metadata on and sets no default comments. It then does three things:

- copies the open ports to the **Observed open ports** field
- creates matching services on the device or VM, unless you turn that option off
- sets exposure to `unknown` on unclassified addresses in declared public space

!!! abstract "Optional, from NetBox Labs: NetBox Assurance"
    NetBox Assurance, a paid add-on for NetBox Enterprise and NetBox Cloud, helps keep the inventory actively maintained. It discovers your network, compares what it finds with the record, and flags each difference as a deviation. Your team reviews each deviation before the record changes. Assurance also brings in data from commercial discovery integrations, such as AWS VPC IPAM for cloud addresses. See the [NetBox Assurance documentation](https://netboxlabs.com/docs/assurance/).

## Step 4: Reconcile

Run script **1. Internet-facing inventory and gaps**. It checks:

- every address in declared public space
- every address marked internet-facing
- the primary address of every internet-facing device or VM

It reports these gaps:

| Gap | What to do |
| --- | --- |
| exposure not classified / exposure unknown | Decide: internet-facing or internal. Discovery found something answering here. |
| not linked to a device or VM | Find the asset, and link the address to its interface or set its NAT (inside) address |
| no system ID / no system ID on device or VM | Set the FISMA system ID on the device or VM |
| no owner | Set the Owner on the address or on its device or VM (NetBox 4.5 and later) |
| IT/OT not set | Set it on the device or VM |
| no exposure justification | Record why exposure is operationally necessary, or mark it for removal (day 90) |
| exposure never reviewed / stale exposure review | Have the owner confirm, then set "Exposure last reviewed" |
| outside declared public space | Common for cloud. Add the range to your declared space, or confirm it's a one-off. |

Discovery sometimes finds something no one claims: a partner agency's system, a shared service, or an address in a block you inherited. Don't delete it. Record what you know in a journal entry on the address, and take it to your Action Officer to resolve.

Use the saved filter **NSPM-19: IP addresses with unknown exposure** as the team's work queue. Bulk edit sets fields on many addresses at once.

## Step 5: Snapshot and keep it current

At day 30, take a dated snapshot:

1. Open **IPAM > IP Addresses**, and apply the saved filter **NSPM-19: internet-facing IP addresses**.
2. Choose **Export > NSPM-19 internet-facing inventory (CSV)**.
3. For the asset-level view, export devices and VMs with **NSPM-19 asset inventory (CSV)**. Its exposure column is worked out the same way as in the scripts, so a device with an internet-facing address shows as internet-facing.

Mark and store the files according to your CUI program (sec. 2(b)).

Record the date you consider the inventory created, for example in your Action Officer's records. On our reading, the sec. 2(a)(vi) clock runs from that date. Confirm that reading with your counsel.

Then keep the inventory dynamic. See [Keeping it dynamic](../keeping-it-dynamic.md).

## Completion criteria

- [ ] All public address space is declared and tagged
- [ ] Discovery runs on a schedule, or recurring nmap scans are imported
- [ ] Every in-scope address is classified
- [ ] Every internet-facing address is linked to an asset and a FISMA system, with a responsible owner
- [ ] Script 1's gap list is empty or has a dated plan
- [ ] The inventory creation date is recorded, and a snapshot is exported

**Next:** [Day 60: High-impact systems](day-60-high-impact-systems.md)
