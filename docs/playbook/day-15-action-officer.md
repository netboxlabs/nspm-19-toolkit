# Day 15: Action Officer and setup

**Deadline:** December 26, 2026 (sec. 6(b))

The memo's first deadline is organizational: designate a senior official as Action Officer and identify that official to the NCD and NSC/HSC staff. Use the same two weeks to put the inventory platform in place, so day 30 isn't spent installing software.

## 1. Name the Action Officer and a working team

The agency's sec. 2(a)(iv) and 2(a)(ix) summaries go to the NCD and NSC/HSC staff through the Action Officer. Behind them you need a small team with reach across:

- **Network and perimeter:** public address space, edge devices, firewalls, NAT, DNS
- **Cloud:** public IPs, load balancers, and endpoints in every commercial cloud account
- **OT and facilities:** building systems, industrial controls, and field devices with any remote access
- **Security operations and vulnerability management:** scanners, CDM, and incident history
- **System owners and ISSOs:** FIPS 199 categorizations and authorization boundaries

## 2. Stand up NetBox

If your agency already runs NetBox, use it. Otherwise, follow [Secure deployment](../secure-deployment.md). A single VM running NetBox in Docker is enough to start, and you can move to a hardened or high-availability deployment later without re-entering data.

Before you load real data, settle with your ISSO where the inventory may live (sec. 2(b)).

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

| Who | NetBox access |
| --- | --- |
| Inventory team | Add and change IPAM, DCIM, and virtualization objects |
| System owners | Change NSPM-19 fields on their own systems (use object permissions with constraints) |
| Action Officer, leadership | View, and run the NSPM-19 scripts |
| Discovery (Diode or the nmap importer) | A dedicated API token |
| AI assistants | A dedicated read-only token ([details](../authorized-ai.md)) |

## 6. Try it on sample data (optional)

On a lab instance, `kit/sample-data/load_sample_data.py` loads a fictional agency with realistic problems. Run the scripts against it so the team knows what the outputs look like before real data arrives.

## Done when

- [ ] The Action Officer is designated and identified to the NCD and NSC/HSC staff
- [ ] NetBox is running in an approved location, with SSO and roles
- [ ] The bootstrap has run, and the scripts are uploaded

**Next:** [Day 30: Internet-facing inventory](day-30-internet-facing-inventory.md)
