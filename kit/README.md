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

Then follow the [plan at a glance](https://netboxlabs.com/docs/resources/nspm-19/plan-at-a-glance/). [Preparing NetBox for NSPM-19](https://netboxlabs.com/docs/resources/nspm-19/playbook/prepare-netbox/) covers these setup steps in more detail.

## What the bootstrap adds

All objects are prefixed `nspm19` or `NSPM-19`, and the bootstrap never deletes anything. Run it with `--dry-run` first to see what it would change.

**Tags:** `nspm19-agency-public`, for your declared public address space, and `nspm19-discovered`, for anything that automated discovery found.

**Custom fields** (in an "NSPM-19" group):

| Field | Name (CSV column is `cf_` + name) | On | Purpose and values |
| --- | --- | --- | --- |
| Exposure | `nspm19_exposure` | Devices, VMs, IPs, services, prefixes | `internet-facing`, `internal`, or `unknown` |
| Exposure justification | `nspm19_exposure_justification` | Devices, VMs, IPs, services | Why exposure is operationally necessary |
| Exposure last reviewed | `nspm19_exposure_reviewed` | Devices, VMs, IPs, services | When someone last confirmed it (YYYY-MM-DD) |
| FISMA system ID | `nspm19_system_id` | Devices, VMs, IPs, services | The information system a component belongs to. Scripts 2 to 6 read it from the device or VM. |
| IT or OT | `nspm19_it_ot` | Devices, VMs | `it` or `ot` |
| FIPS 199 impact | `nspm19_fips199_impact` | Devices, VMs | `high`, `moderate`, or `low` |
| Risk rating | `nspm19_risk` | Devices, VMs, IPs, services | `critical`, `high`, `medium`, or `low` |
| Remediation status | `nspm19_remediation_status` | Devices, VMs, IPs, services | `open`, `in-progress`, `remediated`, `controls-documented`, `exposure-removed`, or `risk-accepted` |
| Controls (where remediation is not feasible) | `nspm19_compensating_controls` | Devices, VMs, IPs, services | Documents controls when timely remediation is not operationally feasible |
| Last vulnerability scan | `nspm19_last_vuln_scan` | Devices, VMs | Date of the last deeper scan (YYYY-MM-DD) |
| Validated critical/high findings | `nspm19_validated_findings` | Devices, VMs | Count of open validated findings |
| End of life / end of support | `nspm19_eol_date` | Devices, VMs, device types, platforms | Set once per model or OS, and override it per asset if needed (YYYY-MM-DD) |
| Replacement target date | `nspm19_replacement_target` | Devices, VMs | Your end-of-life roadmap (YYYY-MM-DD) |
| Observed open ports / Last observed by discovery | `nspm19_observed_ports` / `nspm19_last_observed` | IPs | Written by discovery |

In a CSV import, a choice field takes the lowercase value shown here, not its label.

**Saved filters:** internet-facing IPs, unknown-exposure IPs, high-impact devices and VMs, and open remediation items on devices and VMs.

**Export templates:** scan ranges for nmap (one prefix per line), scanner target list (one address per line), IP inventory CSV, and asset inventory CSV.

## Scripts

Upload [`scripts/nspm19.py`](scripts/nspm19.py) once. It appears as the module **NSPM-19 Toolkit**. Every script can run on demand or on a schedule, and scripts 1 to 6 write CSV or Markdown output that you can download.

How the scripts read the inventory:

- A device or VM counts as internet-facing if it, or any of its IP addresses, is marked internet-facing.
- A public address with no interface of its own belongs to the device or VM of its **NAT (inside)** address.
- The FISMA system ID, FIPS 199 impact, IT or OT, risk, and remediation fields are read from the device or VM. Script 1 flags an internet-facing address whose device or VM has no system ID.
- Script 1 shows each address's owner from NetBox's Owner field, or its device's or VM's owner, and flags addresses with neither. The Owner field needs NetBox 4.5 or later.
- Scripts run with full read access to the inventory, whatever object permissions the user running them has. Grant permission to run them only to people cleared to see the whole inventory.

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
- Script output reflects what is recorded in NetBox. They draft the memo's deliverables, but they don't replace your agency's judgment, risk assessment, or review.
