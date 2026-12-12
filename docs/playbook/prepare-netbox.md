# Preparing NetBox for NSPM-19

**Everyone does this step,** including agencies that already run NetBox. It adds what the rest of the playbook relies on: the NSPM-19 fields, tags, saved filters, export templates, and scripts, plus access for the people who will do the work.

The memo doesn't set a deadline for this step. It takes an afternoon, and finishing it alongside the [Day 15](day-15-action-officer.md) deliverable leaves day 30 for the inventory itself.

This page assumes NetBox 4.4 or later is running. If it isn't yet, start with [Get NetBox running](get-netbox-running.md).

## 1. Get the kit

Download the toolkit to a workstation that can reach NetBox's web interface and API. You need Python 3.10 or later, and the `requests` package.

```bash
git clone https://github.com/netboxlabs/nspm-19-toolkit.git
cd nspm-19-toolkit
python3 -m pip install requests
```

Without `git`, download the repository as a ZIP file from GitHub. For a disconnected network, copy the repository and the `requests` package into the enclave the way you bring in other software. Record the commit you used, so you know which version you're running.

## 2. Create an API token

In NetBox, open your user menu, choose **API Tokens**, and add a token with **write enabled**. The bootstrap needs a user with permission to add and change custom fields, choice sets, tags, saved filters, and export templates, so an administrator usually runs it.

- **NetBox 4.5 and later:** tokens look like `nbt_<key>.<token>`. Use them as shown below.
- **NetBox 4.4:** use a legacy token (a 40-character string). The kit detects which kind you have.

After the bootstrap, give discovery, reporting, and AI integrations their own narrowly scoped tokens (see step 5).

## 3. Run the bootstrap

```bash
export NETBOX_URL=https://netbox.example.gov NETBOX_TOKEN=nbt_xxxx.yyyy
python3 kit/bootstrap/nspm19_bootstrap.py --dry-run   # see what it will add
python3 kit/bootstrap/nspm19_bootstrap.py
```

This adds the NSPM-19 custom fields, tags, saved filters, and export templates. Everything it creates is prefixed `nspm19`, and it never deletes anything. Running it again is safe: it adds what's missing, and it reports settings you've changed without overwriting them (pass `--update` to overwrite).

## 4. Upload the NSPM-19 scripts

In NetBox, go to **Customization > Scripts > Add** and upload `kit/scripts/nspm19.py`. Seven scripts appear under **NSPM-19 Toolkit**. To keep them version-controlled, point a NetBox data source at your copy of this repository instead.

## 5. Set up access

Give each part of the working team (see [Day 15](day-15-action-officer.md)) access suited to its role:

| Who | NetBox access |
| --- | --- |
| Inventory team | Add and change IPAM, DCIM, and virtualization objects |
| System owners | Change NSPM-19 fields on their own systems (use object permissions with constraints) |
| Action Officer, leadership | View, and run the NSPM-19 scripts |
| Discovery (Diode or the nmap importer) | A dedicated API token |
| AI assistants | A dedicated read-only token ([details](../authorized-ai.md)) |

## 6. Try it on sample data (optional)

On a lab instance, `kit/sample-data/load_sample_data.py` loads a fictional agency with realistic problems. Run the scripts against it so the team knows what the outputs look like before real data arrives.

## Completion criteria

- [ ] The kit is downloaded, and the version is recorded
- [ ] The bootstrap has run
- [ ] The seven NSPM-19 scripts are uploaded
- [ ] The working team has NetBox access suited to each role

**Next:** [Day 15: Designate an Action Officer](day-15-action-officer.md)
