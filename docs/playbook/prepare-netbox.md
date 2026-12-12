# Preparing NetBox for NSPM-19

**Everyone does this step,** including agencies that already run NetBox. It adds what the rest of the playbook relies on: the NSPM-19 fields, tags, saved filters, export templates, and scripts, plus access for the people who will do the work.

The memo doesn't set a deadline for this step. It takes an afternoon, and finishing it alongside the [Day 15](day-15-action-officer.md) deliverable leaves day 30 for the inventory itself.

This page assumes NetBox 4.4 or later is running. If it isn't yet, start with [Get NetBox running](get-netbox-running.md).

## 1. Run the bootstrap

```bash
export NETBOX_URL=https://netbox.example.gov NETBOX_TOKEN=nbt_xxxx.yyyy
python3 kit/bootstrap/nspm19_bootstrap.py --dry-run   # see what it will add
python3 kit/bootstrap/nspm19_bootstrap.py
```

This adds the NSPM-19 custom fields, tags, saved filters, and export templates. Everything it creates is prefixed `nspm19`, and it never deletes anything. Running it again is safe: it adds what's missing, and it reports settings you've changed without overwriting them (pass `--update` to overwrite).

## 2. Upload the NSPM-19 scripts

In NetBox, go to **Customization > Scripts > Add** and upload `kit/scripts/nspm19.py`. Seven scripts appear under **NSPM-19 Toolkit**. To keep them version-controlled, point a NetBox data source at your copy of this repository instead.

## 3. Set up access

Give each part of the working team (see [Day 15](day-15-action-officer.md)) access suited to its role:

| Who | NetBox access |
| --- | --- |
| Inventory team | Add and change IPAM, DCIM, and virtualization objects |
| System owners | Change NSPM-19 fields on their own systems (use object permissions with constraints) |
| Action Officer, leadership | View, and run the NSPM-19 scripts |
| Discovery (Diode or the nmap importer) | A dedicated API token |
| AI assistants | A dedicated read-only token ([details](../authorized-ai.md)) |

## 4. Try it on sample data (optional)

On a lab instance, `kit/sample-data/load_sample_data.py` loads a fictional agency with realistic problems. Run the scripts against it so the team knows what the outputs look like before real data arrives.

## Completion criteria

- [ ] The bootstrap has run
- [ ] The seven NSPM-19 scripts are uploaded
- [ ] The working team has NetBox access suited to each role

**Next:** [Day 15: Designate an Action Officer](day-15-action-officer.md)
