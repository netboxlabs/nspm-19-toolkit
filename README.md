# NSPM-19 Compliance Toolkit

**A free toolkit to help federal civilian agencies meet NSPM-19's inventory, risk, and end-of-life requirements, using open source [NetBox](https://github.com/netbox-community/netbox).**

[NSPM-19](https://www.whitehouse.gov/presidential-actions/2026/12/national-security-presidential-memorandum-nspm-19/) (*Strengthening American Cybersecurity in the Era of Super Intelligence*, December 11, 2026) gives each federal civilian agency **30 days** to "identify and create a dynamically maintained inventory of internet-facing information technology (IT) [...] and operational technology (OT) [...] systems, using automated discovery methods where appropriate" (sec. 2(a)(i)). High-impact system identification, risk assessments, deeper vulnerability scanning, removal of unnecessary internet exposure, and an end-of-life replacement roadmap follow within 12 months.

**Read the guide on the NetBox Labs documentation site: [netboxlabs.com/docs/resources/nspm-19](https://netboxlabs.com/docs/resources/nspm-19/).** It lays out the memo's requirements as a step-by-step plan, with a deadline-by-deadline playbook from getting NetBox running to month 12.

This repository contains the toolkit the guide uses:

- **[A working starter kit](kit/README.md)** for NetBox 4.4+ (tested on 4.7):
  - a one-command bootstrap that adds NSPM-19 fields, tags, saved filters, and export templates
  - seven NetBox scripts: discovery sync, inventory and gaps, high-impact register, exposure review, scan scope, end-of-life roadmap, and an Action Officer status summary
  - orb-agent (Public Preview) discovery configuration and an nmap importer
  - setup for connecting agency-authorized AI through the open source NetBox MCP Server
  - a fictional sample agency to practice on
- **[A one-page checklist](https://netboxlabs.com/docs/resources/nspm-19/checklist/)** for the Action Officer.

## Quickstart

Download the latest numbered release from the [releases page](https://github.com/netboxlabs/nspm-19-toolkit/releases) and unpack it. Use a release rather than the `main` branch, and note its number. Then, from the unpacked directory:

```bash
export NETBOX_URL=https://netbox.example.gov NETBOX_TOKEN=nbt_xxxx.yyyy
python3 -m pip install requests
python3 kit/bootstrap/nspm19_bootstrap.py
# Then upload kit/scripts/nspm19.py in NetBox: Customization > Scripts > Add
```

Need NetBox first? See [Get NetBox running](https://netboxlabs.com/docs/resources/nspm-19/playbook/get-netbox-running/). The [Preparing NetBox for NSPM-19](https://netboxlabs.com/docs/resources/nspm-19/playbook/prepare-netbox/) page covers the bootstrap and scripts in more detail. For the whole sequence, start with [the plan at a glance](https://netboxlabs.com/docs/resources/nspm-19/plan-at-a-glance/).

## Contributing to the guide

The guide's source is in [`docs/`](docs/), and its navigation is in [`mkdocs.yml`](mkdocs.yml). The NetBox Labs documentation site syncs it from this repository, so changes merged here appear at [netboxlabs.com/docs/resources/nspm-19](https://netboxlabs.com/docs/resources/nspm-19/) after the next sync. Write plain Markdown: the documentation site converts MkDocs-style admonitions (`!!! note "Title"`) of the standard types, but not custom types or attribute lists.

To preview the guide locally with Zensical:

```bash
python3 -m pip install -r requirements-docs.txt
zensical serve      # preview at http://localhost:8000
```

Corrections and suggestions are welcome as GitHub issues or pull requests.

## Principles

- **Free first.** Everything in the playbook works with free software.
- **Inside your boundary.** Everything runs self-hosted, including on air-gapped networks. The kit's own code makes no outbound calls.
- **Complement, don't replace.** NetBox is the system of record. It works alongside your scanners and CDM tools rather than replacing them.
- **Honest about limits.** Reports reflect what's recorded. Your agency makes the determinations.

## License

The code is licensed [Apache 2.0](LICENSE) and the written guidance [CC BY 4.0](LICENSE-docs). See [NOTICE](NOTICE). Quotations from NSPM-19 are from a U.S. Government work.

This toolkit reflects NetBox Labs' own reading of NSPM-19. It is guidance, not legal advice or an official interpretation, and using it does not by itself establish compliance with NSPM-19. Your agency's counsel and any implementing guidance take precedence.

Published by [NetBox Labs](https://netboxlabs.com/), the commercial steward of NetBox. When the deadlines have passed and you want help running NetBox for the long term, see [Next steps with NetBox Labs](https://netboxlabs.com/docs/resources/nspm-19/next-steps/).
