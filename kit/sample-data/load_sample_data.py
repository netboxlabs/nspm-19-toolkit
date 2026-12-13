#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright NetBox Labs, Inc.
"""Load a small, fictional "Example Agency" dataset for trying out the NSPM-19 toolkit.

Every name is invented, and every address comes from the RFC 5737 documentation
ranges (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) or RFC 1918 private space.
Run it only against a lab or demo NetBox, never production. Run nspm19_bootstrap.py first.

    export NETBOX_URL=http://localhost:8000 NETBOX_TOKEN=nbt_xxxx.yyyy
    python3 load_sample_data.py
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta

import requests

TODAY = date.today()


def d(days: int) -> str:
    return (TODAY + timedelta(days=days)).isoformat()


def scan_meta(*ports):
    """Comments in the format orb-agent network discovery writes (options.emit_scan_metadata)."""
    return json.dumps(
        {
            "hostnames": [],
            "ports": [{"number": n, "protocol": p, "service": s, "state": "open"} for p, n, s in ports],
            "extra_ports": [{"state": "closed", "count": 997}],
        }
    )


class NB:
    def __init__(self, url, token):
        self.base = url.rstrip("/") + "/api"
        self.s = requests.Session()
        scheme = "Bearer" if token.startswith("nbt_") else "Token"
        self.s.headers.update({"Authorization": f"{scheme} {token}", "Accept": "application/json"})

    def get_or_create(self, ep, lookup, payload=None):
        r = self.s.get(f"{self.base}{ep}", params={**lookup, "limit": 1}, timeout=30)
        r.raise_for_status()
        if r.json()["results"]:
            return r.json()["results"][0]
        r = self.s.post(f"{self.base}{ep}", json={**lookup, **(payload or {})}, timeout=30)
        if r.status_code >= 400:
            sys.exit(f"ERROR creating {ep} {lookup}: {r.text[:400]}")
        return r.json()


def main():
    url, token = os.environ.get("NETBOX_URL"), os.environ.get("NETBOX_TOKEN")
    if not url or not token:
        sys.exit("Set NETBOX_URL and NETBOX_TOKEN.")
    nb = NB(url, token)
    tag_public = nb.get_or_create("/extras/tags/", {"slug": "nspm19-agency-public"})
    tag_disc = nb.get_or_create("/extras/tags/", {"slug": "nspm19-discovered"})

    site = nb.get_or_create("/dcim/sites/", {"slug": "example-hq"}, {"name": "Example Agency HQ", "status": "active"})
    mfr = nb.get_or_create("/dcim/manufacturers/", {"slug": "example-networks"}, {"name": "Example Networks"})
    roles = {
        slug: nb.get_or_create("/dcim/device-roles/", {"slug": slug}, {"name": name, "color": color})
        for slug, name, color in [
            ("edge-router", "Edge router", "ff5722"),
            ("firewall", "Firewall", "f44336"),
            ("vpn", "VPN concentrator", "9c27b0"),
            ("server", "Server", "2196f3"),
            ("ot-gateway", "OT gateway", "795548"),
        ]
    }
    types = {
        slug: nb.get_or_create(
            "/dcim/device-types/",
            {"slug": slug},
            {"manufacturer": mfr["id"], "model": model, "custom_fields": {"nspm19_eol_date": eol}},
        )
        for slug, model, eol in [
            ("er-2000", "ER-2000 edge router", d(-200)),  # already past end of support
            ("fw-500", "FW-500 firewall", d(900)),
            ("vpn-100", "VPN-100 concentrator", d(150)),  # reaches end of support soon
            ("srv-1u", "1U server", None),
            ("otg-10", "OTG-10 field gateway", d(-30)),
        ]
    }
    platforms = {
        slug: nb.get_or_create(
            "/dcim/platforms/", {"slug": slug}, {"name": name, "custom_fields": {"nspm19_eol_date": eol}}
        )
        for slug, name, eol in [("exampleos-9", "ExampleOS 9", d(400)), ("legacy-linux-6", "Legacy Linux 6", d(-700))]
    }
    cluster_type = nb.get_or_create(
        "/virtualization/cluster-types/", {"slug": "example-virt"}, {"name": "Example virt"}
    )
    cluster = nb.get_or_create(
        "/virtualization/clusters/",
        {"name": "hq-cluster-1"},
        {"type": cluster_type["id"], "scope_type": "dcim.site", "scope_id": site["id"]},
    )

    for prefix, desc in [("192.0.2.0/24", "Agency public block A"), ("198.51.100.0/24", "Agency public block B")]:
        nb.get_or_create(
            "/ipam/prefixes/",
            {"prefix": prefix},
            {"description": desc, "tags": [tag_public["id"]], "custom_fields": {"nspm19_exposure": "internet-facing"}},
        )

    # name, kind, role, type/platform, cf, interface IPs: (address, ip_cf, comments)
    assets = [
        (
            "hq-edge-01",
            "device",
            "edge-router",
            "er-2000",
            "exampleos-9",
            {
                "nspm19_system_id": "EA-NET-001",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "high",
                "nspm19_exposure": "internet-facing",
                "nspm19_risk": "critical",
                "nspm19_remediation_status": "open",
                "nspm19_last_vuln_scan": d(-45),
                "nspm19_validated_findings": 3,
            },
            [
                (
                    "192.0.2.1/24",
                    {
                        "nspm19_exposure": "internet-facing",
                        "nspm19_exposure_reviewed": d(-10),
                        "nspm19_exposure_justification": "Agency internet edge",
                    },
                    scan_meta(("tcp", 22, "ssh"), ("tcp", 443, "https"), ("udp", 161, "snmp")),
                )
            ],
        ),
        (
            "hq-fw-01",
            "device",
            "firewall",
            "fw-500",
            "exampleos-9",
            {
                "nspm19_system_id": "EA-NET-001",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "high",
                "nspm19_exposure": "internet-facing",
                "nspm19_risk": "medium",
                "nspm19_remediation_status": "remediated",
                "nspm19_last_vuln_scan": d(-5),
                "nspm19_validated_findings": 0,
            },
            [
                (
                    "192.0.2.2/24",
                    {
                        "nspm19_exposure": "internet-facing",
                        "nspm19_exposure_reviewed": d(-5),
                        "nspm19_exposure_justification": "Perimeter firewall outside interface",
                    },
                    "",
                )
            ],
        ),
        (
            "hq-vpn-01",
            "device",
            "vpn",
            "vpn-100",
            "exampleos-9",
            {
                "nspm19_system_id": "EA-NET-001",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "moderate",
                "nspm19_exposure": "internet-facing",
                "nspm19_risk": "high",
                "nspm19_remediation_status": "in-progress",
                "nspm19_replacement_target": d(120),
            },
            [
                (
                    "192.0.2.10/24",
                    {
                        "nspm19_exposure": "internet-facing",
                        "nspm19_exposure_justification": "Remote access VPN for staff",
                    },
                    scan_meta(("tcp", 443, "https")),
                )
            ],
        ),
        (
            "benefits-web-01",
            "vm",
            "server",
            None,
            "legacy-linux-6",
            {
                "nspm19_system_id": "EA-BEN-002",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "high",
                "nspm19_exposure": "internet-facing",
                "nspm19_risk": "high",
                "nspm19_remediation_status": "controls-documented",
                "nspm19_compensating_controls": "WAF in blocking mode; source restrictions on admin paths",
                "nspm19_replacement_target": d(500),
            },
            [
                (
                    "198.51.100.20/24",
                    {
                        "nspm19_exposure": "internet-facing",
                        "nspm19_exposure_reviewed": d(-200),
                        "nspm19_exposure_justification": "Public benefits portal",
                    },
                    scan_meta(("tcp", 443, "https"), ("tcp", 3306, "mysql")),
                )
            ],
        ),
        (
            "permits-api-01",
            "vm",
            "server",
            None,
            None,
            {
                "nspm19_system_id": "EA-PER-003",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "moderate",
                "nspm19_exposure": "internet-facing",
            },
            [
                (
                    "198.51.100.30/24",
                    {"nspm19_exposure": "internet-facing", "nspm19_exposure_reviewed": d(-3)},
                    scan_meta(("tcp", 443, "https"), ("tcp", 3389, "ms-wbt-server")),
                )
            ],
        ),
        (
            "pumpstation-gw-01",
            "device",
            "ot-gateway",
            "otg-10",
            None,
            {"nspm19_system_id": "EA-FAC-004", "nspm19_it_ot": "ot", "nspm19_exposure": "internet-facing"},
            [("198.51.100.40/24", {}, scan_meta(("tcp", 502, "modbus"), ("tcp", 23, "telnet")))],
        ),
        (
            "intranet-01",
            "vm",
            "server",
            None,
            "legacy-linux-6",
            {
                "nspm19_system_id": "EA-INT-005",
                "nspm19_it_ot": "it",
                "nspm19_fips199_impact": "low",
                "nspm19_exposure": "internal",
            },
            [("10.20.0.15/24", {"nspm19_exposure": "internal"}, "")],
        ),
    ]

    # NetBox 4.5 and later have an Owner field. Leave some systems without one so script 1 shows the gap.
    owners = {}
    if nb.s.get(f"{nb.base}/users/owners/", params={"limit": 1}, timeout=30).status_code == 200:
        group = nb.get_or_create("/users/owner-groups/", {"name": "Example Agency"})
        owners = {
            system: nb.get_or_create("/users/owners/", {"name": owner}, {"group": group["id"]})["id"]
            for system, owner in [("EA-NET-001", "Network Operations"), ("EA-BEN-002", "Benefits Program Office")]
        }

    for name, kind, role, dtype, platform, cfs, ips in assets:
        if kind == "device":
            obj = nb.get_or_create(
                "/dcim/devices/",
                {"name": name, "site_id": site["id"]},
                {
                    "site": site["id"],
                    "role": roles[role]["id"],
                    "device_type": types[dtype]["id"],
                    "platform": platforms[platform]["id"] if platform else None,
                    "status": "active",
                    "custom_fields": cfs,
                },
            )
            iface = nb.get_or_create(
                "/dcim/interfaces/",
                {"device_id": obj["id"], "name": "eth0"},
                {"device": obj["id"], "type": "1000base-t"},
            )
            otype = "dcim.interface"
        else:
            obj = nb.get_or_create(
                "/virtualization/virtual-machines/",
                {"name": name},
                {
                    "cluster": cluster["id"],
                    "role": roles[role]["id"],
                    "status": "active",
                    "platform": platforms[platform]["id"] if platform else None,
                    "custom_fields": cfs,
                },
            )
            iface = nb.get_or_create(
                "/virtualization/interfaces/",
                {"virtual_machine_id": obj["id"], "name": "eth0"},
                {"virtual_machine": obj["id"]},
            )
            otype = "virtualization.vminterface"
        for addr, ipcf, comments in ips:
            tags = [tag_disc["id"]] if comments else []
            ip = nb.get_or_create(
                "/ipam/ip-addresses/",
                {"address": addr},
                {
                    "assigned_object_type": otype,
                    "assigned_object_id": iface["id"],
                    "custom_fields": {**ipcf, "nspm19_system_id": cfs.get("nspm19_system_id")},
                    "comments": comments,
                    "tags": tags,
                },
            )
            ep = "/dcim/devices/" if kind == "device" else "/virtualization/virtual-machines/"
            nb.s.patch(f"{nb.base}{ep}{obj['id']}/", json={"primary_ip4": ip["id"]}, timeout=30).raise_for_status()
        if owner := owners.get(cfs.get("nspm19_system_id")):
            ep = "/dcim/devices/" if kind == "device" else "/virtualization/virtual-machines/"
            nb.s.patch(f"{nb.base}{ep}{obj['id']}/", json={"owner": owner}, timeout=30).raise_for_status()

    # Addresses discovery found but nobody has classified yet (inventory gaps)
    for addr, ports in [
        ("192.0.2.77/24", [("tcp", 80, "http"), ("tcp", 8443, "https-alt")]),
        ("198.51.100.99/24", [("tcp", 21, "ftp")]),
    ]:
        nb.get_or_create(
            "/ipam/ip-addresses/",
            {"address": addr},
            {"comments": scan_meta(*ports), "tags": [tag_disc["id"]], "description": "Found by network discovery"},
        )
    # Internet-facing cloud address outside the declared public space
    nb.get_or_create(
        "/ipam/ip-addresses/",
        {"address": "203.0.113.50/32"},
        {
            "description": "Cloud-hosted public endpoint",
            "custom_fields": {"nspm19_exposure": "internet-facing", "nspm19_system_id": "EA-PER-003"},
        },
    )
    print("Sample data loaded: Example Agency (fictional).")


if __name__ == "__main__":
    main()
