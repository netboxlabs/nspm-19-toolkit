# NSPM-19 Compliance Toolkit

**A free toolkit to help federal civilian agencies meet NSPM-19's inventory, risk, and end-of-life requirements, using open source [NetBox](https://github.com/netbox-community/netbox).**

NSPM-19 (*Strengthening American Cybersecurity in the Era of Super Intelligence*, December 11, 2026) gives each federal civilian agency **30 days** to "identify and create a dynamically maintained inventory of internet-facing information technology (IT) [...] and operational technology (OT) [...] systems, using automated discovery methods where appropriate" (sec. 2(a)(i)). High-impact system identification, risk assessments, deeper vulnerability scanning, removal of unnecessary internet exposure, and an end-of-life replacement roadmap follow within 12 months.

This repository contains:

- **[A guide](docs/index.md)**, also published as a website. It covers the memo at a glance, a requirements matrix, and a deadline-by-deadline playbook from day 15 to month 12.
- **[A working starter kit](kit/README.md)** for NetBox 4.4+ (tested on 4.7):
  - a one-command bootstrap that adds NSPM-19 fields, tags, saved filters, and export templates
  - seven NetBox scripts: discovery sync, inventory and gaps, high-impact register, exposure review, scan scope, end-of-life roadmap, and an Action Officer status summary
  - orb-agent (Public Preview) discovery configuration and an nmap importer
  - setup for connecting agency-authorized AI through the open source NetBox MCP Server
  - a fictional sample agency to practice on
- **[A one-page checklist](docs/checklist.md)** for the Action Officer.

## Quickstart

```bash
export NETBOX_URL=https://netbox.example.gov NETBOX_TOKEN=nbt_xxxx.yyyy
python3 -m pip install requests
python3 kit/bootstrap/nspm19_bootstrap.py
# Then upload kit/scripts/nspm19.py in NetBox: Customization > Scripts > Add
```

Need NetBox first? See [kit/deploy](kit/deploy/README.md). Start with the [Day 30 playbook](docs/playbook/day-30-internet-facing-inventory.md).

## Build the site

```bash
python3 -m pip install -r requirements-docs.txt   # Zensical
zensical serve      # preview at http://localhost:8000
zensical build      # static site in ./site
```

## Principles

- **Free first.** Everything in the playbook works with free software.
- **Inside your boundary.** Everything runs self-hosted, including on air-gapped networks. The kit's own code makes no outbound calls.
- **Complement, don't replace.** NetBox is the system of record. It works alongside your scanners and CDM tools rather than replacing them.
- **Honest about limits.** Reports reflect what's recorded. Your agency makes the determinations.

## License

The code is licensed [Apache 2.0](LICENSE) and the written guidance [CC BY 4.0](LICENSE-docs). See [NOTICE](NOTICE). Quotations from NSPM-19 are from a U.S. Government work.

This toolkit is guidance, not legal advice. Using it does not by itself establish compliance with NSPM-19.

Published by [NetBox Labs](https://netboxlabs.com/), the commercial steward of NetBox. When the deadlines have passed and you want help running NetBox for the long term, see [Beyond the deadline](docs/beyond-the-deadline.md).
