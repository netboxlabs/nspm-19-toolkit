# Secure deployment

> "Inventories and assessments under this section shall be handled and protected consistent with their sensitivity, including as controlled unclassified information or classified information where appropriate."
> — NSPM-19 sec. 2(b)

An inventory of every internet-facing system, its open ports, and its unremediated vulnerabilities is exactly what an attacker wants. Deploy it accordingly, and talk to your ISSO before you load real data.

## Where to run it

**Inside your authorization boundary**, on an internal network. NetBox itself should never be internet-facing. Self-hosted NetBox Community gives you full control over location, network exposure, and data handling. It runs on a VM, on Kubernetes, or in a disconnected (air-gapped) enclave. The toolkit's own code makes no outbound calls. Installing packages, pulling images, and any AI model you connect do, so plan for those.

## Two ways to install

**Containers (fastest).** [netbox-docker](https://github.com/netbox-community/netbox-docker) release 5.1.2 ships NetBox 4.7. The kit's [deploy guide](https://github.com/netboxlabs/nspm-19-toolkit/blob/main/kit/deploy/README.md) has the commands.

**Native install.** Follow the [NetBox installation guide](https://netboxlabs.com/docs/netbox/installation/), which covers PostgreSQL, Redis, gunicorn, and nginx. Agencies that standardize on RHEL or a RHEL-compatible OS with FIPS mode on and SELinux enforcing should validate NetBox and its dependencies on their approved baseline image before production.

## Hardening checklist

- [ ] Internal network only. A TLS-terminating reverse proxy your agency already trusts sits in front.
- [ ] TLS between components when PostgreSQL and Redis run on separate hosts
- [ ] Single sign-on through your identity provider. NetBox supports SSO (Okta, Entra ID, and others) and LDAP.
- [ ] Least privilege: separate roles for the inventory team, system owners, and leadership, and dedicated scoped tokens for discovery, reporting, and AI integrations
- [ ] Change logging on (the default), with retention long enough to cover your reporting period
- [ ] Scheduled PostgreSQL backups, with restores tested
- [ ] NetBox, OS, and Python dependency patching on your normal cycle
- [ ] Exports and reports marked according to your CUI program before they're shared

## Discovery components

orb-agent (Public Preview) needs to reach the networks it scans, and it sends results to Diode, which writes to NetBox. Keep Diode inside your boundary, and use a TLS target (`grpcs://`) so client credentials and results are encrypted in transit. For an outside-in view of your exposure, don't open a path from the internet to Diode: run nmap from the external vantage point and carry the XML back to import (see the [Day 30 playbook](playbook/day-30-internet-facing-inventory.md)). If you do run orb-agent outside the perimeter, that requires exposing Diode's ingest endpoint. Do it only with your ISSO's approval, TLS, source restrictions, and an authenticated proxy. Store device credentials in a secrets manager: orb-agent supports HashiCorp Vault, CyberArk, Delinea, and others. Its Diode client credentials should be used for nothing else.

## Disconnected networks

NetBox, orb-agent, and this kit all work without internet access. Mirror the container images, the Python packages, and this repository into the enclave.

Commercial, supported deployment options are described in [Beyond the deadline](beyond-the-deadline.md).
