# NSPM-19 starter kit

Everything here is free to use. The kit's own code is licensed Apache 2.0. It works with NetBox Community, NetBox Enterprise, and NetBox Cloud. It was tested on NetBox 4.7.7 and needs NetBox 4.4 or later.

| Folder | What it is | Memo provision |
| --- | --- | --- |
| [`deploy/`](deploy/README.md) | Stand up NetBox (and, optionally, Diode for automated discovery) inside your authorization boundary | 2(a)(i), 2(b) |
| [`bootstrap/`](bootstrap/nspm19_bootstrap.py) | One command that adds the NSPM-19 tags, custom fields, saved filters, and export templates | All of sec. 2 |
| [`scripts/`](scripts/nspm19.py) | Seven NetBox custom scripts: discovery sync, inventory and gaps, high-impact register, exposure review, scan scope, end-of-life roadmap, and status summary | 2(a)(i)–(ix) |
| [`export-templates/`](export-templates/) | Scanner target lists and CSV inventory exports (installed by the bootstrap) | 2(a)(i), 2(a)(vii) |
| [`discovery/`](discovery/agent.yaml) | orb-agent (open source, Public Preview) configuration for recurring discovery of your public address space | 2(a)(i) |
| [`import/`](import/nmap_to_netbox.py) | Load existing nmap scan results into NetBox, with no agent required | 2(a)(i) |
| [`ai/`](ai/README.md) | Connect agency-authorized AI models to the inventory through the open source NetBox MCP Server | sec. 2(a), "using SI models and SI-enabled tools as authorized" |
| [`sample-data/`](sample-data/) | A fictional "Example Agency" dataset for trying everything in a lab | n/a |

## Quickstart (lab)

```bash
# 1. NetBox 4.7 in Docker (see deploy/README.md for production guidance)
git clone -b 5.1.2 https://github.com/netbox-community/netbox-docker.git && cd netbox-docker
cp docker-compose.override.yml.example docker-compose.override.yml
docker compose pull && docker compose up -d
docker compose exec netbox /opt/netbox/netbox/manage.py createsuperuser
# Create an API token for your user in the NetBox UI: User menu > API Tokens.

# 2. Prepare NetBox for NSPM-19 (needs Python 3.10+ and the requests package)
#    Use the latest numbered release: https://github.com/netboxlabs/nspm-19-toolkit/releases
cd /path/to/nspm-19-toolkit   # the unpacked release
python3 -m pip install requests
export NETBOX_URL=http://localhost:8000 NETBOX_TOKEN=nbt_xxxx.yyyy
python3 kit/bootstrap/nspm19_bootstrap.py

# 3. Optional: load the fictional sample agency
python3 kit/sample-data/load_sample_data.py

# 4. Upload the scripts: Customization > Scripts > Add, then choose kit/scripts/nspm19.py
#    (or, with a v2 nbt_ token; use "Token" instead of "Bearer" for older v1 tokens:
#     curl -X POST -H "Authorization: Bearer $NETBOX_TOKEN" -F file=@kit/scripts/nspm19.py \
#          $NETBOX_URL/api/extras/scripts/upload/)
```

Then follow the [plan at a glance](https://netboxlabs.com/docs/learn/nspm-19/plan-at-a-glance/). [Preparing NetBox for NSPM-19](https://netboxlabs.com/docs/learn/nspm-19/playbook/prepare-netbox/) covers these setup steps in more detail.

## What the bootstrap adds

All objects are prefixed `nspm19` or `NSPM-19`, and the bootstrap never deletes anything. Run it with `--dry-run` first to see what it would change.

**Tags:** `nspm19-agency-public`, for your declared public address space, and `nspm19-discovered`, for anything that automated discovery found.

**Custom fields** (in an "NSPM-19" group):

| Field | On | Purpose |
| --- | --- | --- |
| Exposure (`nspm19_exposure`) | Devices, VMs, IPs, services, prefixes | Internet-facing / internal only / unknown |
| Exposure justification | Devices, VMs, IPs, services | Why exposure is operationally necessary |
| Exposure last reviewed | Devices, VMs, IPs, services | When someone last confirmed it |
| FISMA system ID | Devices, VMs, IPs, services | Ties components to the information system they belong to |
| IT or OT | Devices, VMs | The memo covers both |
| FIPS 199 impact | Devices, VMs | High / moderate / low |
| Risk rating | Devices, VMs, IPs, services | Result of your risk assessment |
| Remediation status | Devices, VMs, IPs, services | Open, in progress, remediated, controls documented, exposure removed, risk accepted |
| Controls (where remediation is not feasible) | Devices, VMs, IPs, services | Documents controls when timely remediation is not operationally feasible |
| Last vulnerability scan / Validated critical/high findings | Devices, VMs | Scan coverage and results |
| End of life / end of support | Devices, VMs, device types, platforms | Set once per model or OS, and override it per asset if needed |
| Replacement target date | Devices, VMs | Your end-of-life roadmap |
| Observed open ports / Last observed by discovery | IPs | Written by discovery |

**Saved filters:** internet-facing IPs, unknown-exposure IPs, high-impact devices and VMs, and open remediation items on devices and VMs.

**Export templates:** scan ranges for nmap (one prefix per line), scanner target list (one address per line), IP inventory CSV, and asset inventory CSV.

## Scripts

Upload [`scripts/nspm19.py`](scripts/nspm19.py) once. It appears as the module **NSPM-19 Toolkit**. Every script can run on demand or on a schedule, and scripts 1 to 6 write CSV or Markdown output that you can download.

How the scripts read the inventory:

- A device or VM counts as internet-facing if it, or any of its IP addresses, is marked internet-facing.
- A public address with no interface of its own belongs to the device or VM of its **NAT (inside)** address.
- Script 1 shows each address's owner from NetBox's Owner field (NetBox 4.5 and later), or its device's or VM's owner.

| Script | Writes to NetBox? | Output |
| --- | --- | --- |
| 0. Sync discovered ports | Yes, when run with "Commit changes" | Copies orb-agent scan results into the "Observed open ports" field. Optionally models them as Services. Flags newly discovered public addresses as "unknown" exposure. |
| 1. Internet-facing inventory and gaps | No | Coverage measures and a list of every in-scope address with its gaps |
| 2. High-impact system register | No | High-impact assets, uncategorized internet-facing assets, and categorization inconsistencies |
| 3. Internet exposure review | No | Exposure that is rarely operationally necessary, plus missing justifications |
| 4. Deep vulnerability scan scope | No | Risk-ordered scan phases and a plain target list |
| 5. End-of-life replacement roadmap | No | Prioritized roadmap with missing or late target dates |
| 6. Status summary for the Action Officer | No | Draft written summary in the shape of sec. 2(a)(ix) |

## Requirements and limits

- NetBox 4.4 or later. Tested on NetBox 4.7.7 (netbox-docker 5.1.2), and the host-side tools on Python 3.14. Versions 4.4 to 4.6 are supported by design but not yet tested.
- The bootstrap, importer, and sample loader need Python 3.10+ and `requests`. The scripts run inside NetBox.
- NetBox is the inventory and system of record. It is not a vulnerability scanner. The kit scopes your scanners, records what they find, and reports on it. Keep using the scanners and CDM tools your agency already runs.
- The reports reflect what is recorded in NetBox. They draft the memo's deliverables, but they don't replace your agency's judgment, risk assessment, or review.
