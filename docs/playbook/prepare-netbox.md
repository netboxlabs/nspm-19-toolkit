---
description: "Add the toolkit's fields, saved filters, export templates, and scripts to NetBox, and set up access for the working team."
---

# Preparing NetBox for NSPM-19

**Everyone does this step,** including agencies that already run NetBox. It adds what the rest of the playbook relies on: the NSPM-19 fields, tags, saved filters, export templates, and scripts, plus access for the people who will do the work.

The memo doesn't set a deadline for this step. It takes an afternoon, and finishing it alongside the [Day 15](day-15-action-officer.md) deliverable leaves day 30 for the inventory itself.

This page assumes NetBox 4.4 or later is running. If it isn't yet, start with [Get NetBox running](get-netbox-running.md). The toolkit has been tested on NetBox 4.7. On 4.4 to 4.6, try it on a lab instance first (step 6).

## 1. Get the kit

Use a numbered release of the toolkit, not the `main` branch. Each release is tested as a whole, and its number tells you, and anyone reviewing your work, exactly which version you ran.

Download the latest release from the [releases page](https://github.com/netboxlabs/nspm-19-toolkit/releases) to a workstation that can reach NetBox's web interface and API, and unpack it. You need Python 3.10 or later, and the `requests` package. Or clone the release's tag with `git`, replacing `vX.Y.Z` with the latest release number:

```bash
git clone --branch vX.Y.Z --depth 1 https://github.com/netboxlabs/nspm-19-toolkit.git
cd nspm-19-toolkit
python3 -m pip install requests
```

For a disconnected network, bring the release archive and the `requests` package into the enclave the way you bring in other software. Record the release number you're running. When you upgrade to a later release, read its release notes, then run the bootstrap and upload the scripts again.

## 2. Create an API token

In NetBox, open your user menu, choose **API Tokens**, and add a token with **write enabled**. The bootstrap needs a user with permission to add and change custom fields, choice sets, tags, saved filters, and export templates, so an administrator usually runs it.

- **NetBox 4.5 and later:** tokens look like `nbt_<key>.<token>`. Use them as shown below.
- **NetBox 4.4:** use a legacy token (a 40-character string). The kit detects which kind you have.

After the bootstrap, give discovery and AI integrations their own narrowly scoped tokens (see step 5).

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

!!! warning "Script output covers the whole inventory"
    The NSPM-19 scripts read every record in NetBox, whatever object permissions the person running them has. A system owner whose permissions are limited to their own systems would still see everything in a script's output. Give permission to run the scripts only to people cleared to see the whole inventory (sec. 2(b)).

## 6. Try it on sample data (optional)

On a lab instance, `kit/sample-data/load_sample_data.py` loads a fictional agency with realistic problems. Run the scripts against it so the team knows what the outputs look like before real data arrives.

## Completion criteria

- [ ] A numbered release of the kit is downloaded, and its release number is recorded
- [ ] The bootstrap has run
- [ ] The seven NSPM-19 scripts are uploaded
- [ ] The working team has NetBox access suited to each role

**Next:** [Day 15: Designate an Action Officer](day-15-action-officer.md)
