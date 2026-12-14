---
description: "Choose how to run NetBox, deploy it inside your boundary, and harden it before you load NSPM-19 data."
---

# Get NetBox running

!!! tip "Already running NetBox 4.4 or later?"
    Skip ahead to [Preparing NetBox for NSPM-19](prepare-netbox.md). Before you load NSPM-19 data, skim the [hardening checklist](#hardening-checklist) below to confirm your instance suits it.

The memo doesn't set a deadline for this step, but every later step depends on it. Aim to finish it in the first week, alongside naming your Action Officer, so the 30-day inventory clock isn't spent installing software.

## Mind sec. 2(b) from the start

> Inventories and assessments under this section shall be handled and protected consistent with their sensitivity, including as controlled unclassified information or classified information where appropriate.

An inventory of every internet-facing system, its open ports, and its unremediated vulnerabilities is exactly what an attacker wants. Talk to your ISSO about where it may live before you load real data. That conversation decides which of the options below fits.

## Choose how to run NetBox

The toolkit targets NetBox 4.4 and later, and it uses only core NetBox features: custom fields, tags, saved filters, export templates, and custom scripts. It has been tested on NetBox 4.7, so a new deployment should use the latest 4.7 release or later.

**NetBox Community: free, open source, self-hosted.** This is what the toolkit is built and tested on, and it's enough for everything in this guide. You run it on your own infrastructure, inside your boundary, including on disconnected networks. You also support it yourself: installation, upgrades, backups, and high availability are your team's job. Start here if you want to begin today without a procurement action. See [Deploy NetBox Community](#deploy-netbox-community) below.

**NetBox Enterprise: self-hosted, supported by NetBox Labs.** NetBox Enterprise also runs on your own infrastructure, inside your boundary. It adds push-button installation, supported upgrades, built-in backup and restore, SSO and LDAP, and 24/7 support for high-priority issues. It has three tiers: Professional, Premium, and Air Gap. Air Gap is an appliance tier for disconnected networks.

**NetBox Cloud: run for you by NetBox Labs.** NetBox Labs handles upgrades, security patches, and backups. On NetBox Cloud, custom scripts, which the toolkit uses, need a paid plan, because the Free plan doesn't include them. As with any hosted service, confirm that it fits your agency's authorization requirements and the sensitivity of your inventory data (sec. 2(b)) before you load NSPM-19 data.

Whichever you choose, the toolkit and your data work the same way, and you can move later. A Community database carries over to NetBox Enterprise or NetBox Cloud. For editions, capabilities, and contacts, see [Next steps with NetBox Labs](../next-steps.md). The rest of this page covers the do-it-yourself Community path.

## Deploy NetBox Community

A single VM running NetBox in containers is enough to start. Later you can move to a hardened or high-availability deployment without re-entering data.

**Containers (fastest).** [netbox-docker](https://github.com/netbox-community/netbox-docker) is the community-maintained container distribution. Release 5.1.2 ships NetBox 4.7. The kit's [deploy guide](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/deploy/README.md) has the commands, and the first start takes a few minutes while the database is set up.

**Native install.** Follow the [NetBox installation guide](https://netboxlabs.com/docs/netbox/installation/), which covers PostgreSQL, Redis, gunicorn, and nginx. If your agency standardizes on RHEL or a RHEL-compatible OS, with FIPS mode on and SELinux enforcing, validate NetBox and its dependencies on your approved baseline image before production.

## Hardening checklist

- [ ] Internal network only. NetBox itself should never be internet-facing. Put a TLS-terminating reverse proxy that your agency already trusts in front of it.
- [ ] Use TLS between components when PostgreSQL and Redis run on separate hosts.
- [ ] Single sign-on through your identity provider. NetBox supports SSO (Okta, Entra ID, and others) and LDAP.
- [ ] Least privilege:
    - separate roles for the inventory team, system owners, and leadership
    - dedicated, scoped tokens for discovery, reporting, and AI integrations
- [ ] Change logging on (it is by default), with retention long enough to cover your reporting period.
- [ ] Scheduled PostgreSQL backups, with restores tested.
- [ ] Patch NetBox, the OS, and Python dependencies on your normal cycle.
- [ ] Mark exports and reports according to your CUI program before you share them.

## Discovery components

orb-agent (open source, Public Preview) needs to reach the networks it scans. It sends its results to Diode, which writes them to NetBox. Diode is free to use under the NetBox Limited Use License. The kit's nmap importer is an alternative that needs only the NetBox API.

- **Keep Diode inside your boundary.** Use a TLS target (`grpcs://`), so client credentials and results are encrypted in transit.
- **Get the outside-in view without opening a path in.** To see what the internet sees, don't open a path from the internet to Diode. Run nmap from an external vantage point and carry the XML back inside to import. See the [Day 30 playbook](day-30-internet-facing-inventory.md).
- **If you do run orb-agent outside the perimeter,** that means exposing Diode's ingest endpoint. Do it only with your ISSO's approval, TLS, source restrictions, and an authenticated proxy.
- **Store device credentials in a secrets manager.** orb-agent supports HashiCorp Vault, CyberArk, Delinea, and others.
- **Give orb-agent its own Diode client credentials,** and use them for nothing else.

## Disconnected networks

!!! abstract "Optional, from NetBox Labs: NetBox Enterprise Air Gap"
    For a fully supported deployment on a disconnected network, NetBox Enterprise's Air Gap tier is an appliance built for that environment. It runs inside your enclave, on your infrastructure. NetBox Labs supports it, including 24/7 support for high-priority issues, and it includes access to SOC 2 reports and penetration test results. That makes it an option where your inventory must be handled as classified information (sec. 2(b)). Your agency's authorizing official decides whether it meets your requirements. See the [Air Gap documentation](https://netboxlabs.com/docs/enterprise/nbe-airgap-appliance/).

NetBox, orb-agent, and this kit all work without internet access. The kit's own code makes no outbound calls. To set them up inside the enclave, mirror the container images, the Python packages, and this repository. Package installs, image pulls, and any AI model you connect do make outbound calls, so plan for them.

## Completion criteria

- [ ] Your ISSO agrees where the inventory may live (sec. 2(b))
- [ ] NetBox 4.4 or later is running in that location
- [ ] The hardening checklist is complete, or has a dated plan
- [ ] SSO and roles are in place for the people who will work in it

**Next:** [Preparing NetBox for NSPM-19](prepare-netbox.md)
