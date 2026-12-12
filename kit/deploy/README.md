# Deploying NetBox for NSPM-19

NSPM-19 sec. 2(b) says inventories and assessments "shall be handled and protected consistent with their sensitivity, including as controlled unclassified information or classified information where appropriate." An inventory of internet-facing systems, their open ports, and their unremediated vulnerabilities is a roadmap for an attacker, so deploy NetBox the way you would any system holding sensitive security data. Ask your ISSO where the inventory belongs before you load real data.

This page covers self-hosted NetBox Community, which is free and enough for everything in the toolkit. To compare it with NetBox Enterprise and NetBox Cloud, see [Day 0: Get NetBox running](../../docs/playbook/day-0-netbox.md).

## Option A: NetBox Community with Docker (fastest)

[netbox-docker](https://github.com/netbox-community/netbox-docker) is the community-maintained container distribution. Release 5.1.2 ships NetBox 4.7.

```bash
git clone -b 5.1.2 https://github.com/netbox-community/netbox-docker.git
cd netbox-docker
cp docker-compose.override.yml.example docker-compose.override.yml
# Edit docker-compose.override.yml: bind the port to localhost or an internal interface only,
# and put a TLS-terminating reverse proxy you already trust in front of it.
docker compose pull
docker compose up -d
docker compose exec netbox /opt/netbox/netbox/manage.py createsuperuser
```

The first start runs database migrations and can take several minutes.

## Option B: NetBox Community on a hardened host

Follow the [NetBox installation guide](https://netboxlabs.com/docs/netbox/installation/) (PostgreSQL, Redis, gunicorn, and nginx). Many agencies standardize on RHEL or a RHEL-compatible OS with FIPS mode on and SELinux enforcing. Before you go to production, test NetBox and its web server, database, and Redis connections on your agency's approved baseline image with FIPS mode on.

## Hardening checklist

- [ ] Host inside your authorization boundary, on an internal network. NetBox itself should not be internet-facing.
- [ ] TLS everywhere: browser to proxy, NetBox to PostgreSQL and Redis where they run on separate hosts.
- [ ] Single sign-on through your identity provider. NetBox supports SSO with Okta, Entra ID, and others through python-social-auth ([docs](https://netboxlabs.com/docs/netbox/administration/authentication/overview/)), plus LDAP.
- [ ] Least-privilege permissions. Give discovery, reporting, and AI integrations their own read-only or narrowly scoped API tokens.
- [ ] Keep the change log on (it is by default). It records who changed what and when, which you'll want for audit evidence.
- [ ] Back up PostgreSQL on a schedule, and test the restore.
- [ ] Patch NetBox, its OS, and its Python dependencies on your normal cycle, and subscribe to [NetBox releases](https://github.com/netbox-community/netbox/releases).
- [ ] Mark exports and reports per your agency's CUI program before you share them.

## Optional: Diode for automated discovery

orb-agent sends what it discovers to NetBox through **Diode**, an ingestion service with a NetBox plugin. Diode is free to use under the NetBox Limited Use License, and orb-agent is open source under Apache 2.0 (Public Preview). If you'd rather not run either yet, use [`../import/nmap_to_netbox.py`](../import/nmap_to_netbox.py), which needs nothing but the NetBox API.

1. Deploy the Diode server with its quickstart. See [Diode: Getting Started](https://github.com/netboxlabs/diode/blob/develop/GET_STARTED.md).
2. Install the Diode NetBox plugin (`netboxlabs-diode-netbox-plugin`) and configure it, as that guide describes. With netbox-docker, add the plugin to a custom image ([netbox-docker: using plugins](https://github.com/netbox-community/netbox-docker/wiki/Using-Netbox-Plugins)).
3. In NetBox, create a Diode client credential for orb-agent and export it as `DIODE_CLIENT_ID` and `DIODE_CLIENT_SECRET`.
4. Edit [`../discovery/agent.yaml`](../discovery/agent.yaml) and run it with `dry_run: true` first.
5. Upload the NSPM-19 scripts and schedule **0. Sync discovered ports** to run after each discovery run.

## Air-gapped and disconnected networks

Everything in this kit works offline. The NetBox and orb-agent container images, the Python packages, and this repository can be mirrored into a disconnected environment. The kit's own code makes no outbound calls.

For supported deployment options from NetBox Labs, see [Next steps with NetBox Labs](../../docs/next-steps.md).
