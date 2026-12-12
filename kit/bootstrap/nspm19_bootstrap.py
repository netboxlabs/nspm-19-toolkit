#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright NetBox Labs, Inc.
"""Prepare a NetBox instance for NSPM-19 inventory and risk tracking.

Creates the tags, custom field choice sets, custom fields, saved filters, and
export templates the NSPM-19 toolkit relies on. Every object it touches is
named "nspm19..." or "NSPM-19...". It never deletes anything.

Running it again is safe. It creates whatever is missing and only ever adds
object types and choices to existing objects. Settings you've changed (labels,
descriptions, filters, template code) are reported but left alone unless you
pass --update.

Usage:
    export NETBOX_URL=https://netbox.example.gov
    export NETBOX_TOKEN=nbt_xxxx.yyyy      # needs write access to extras
    python3 nspm19_bootstrap.py [--dry-run]

Requires Python 3.10+ and the "requests" package. Targets NetBox 4.4 or later.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import requests

GROUP = "NSPM-19"

DEVICE = "dcim.device"
DEVICE_TYPE = "dcim.devicetype"
PLATFORM = "dcim.platform"
VM = "virtualization.virtualmachine"
IP = "ipam.ipaddress"
SERVICE = "ipam.service"
PREFIX = "ipam.prefix"

ASSETS = [DEVICE, VM]
EXPOSABLE = [DEVICE, VM, IP, SERVICE]

TAGS = [
    {
        "name": "nspm19-agency-public",
        "slug": "nspm19-agency-public",
        "color": "f44336",
        "description": "Declared agency-registered public (internet-routable) address space. "
        "NSPM-19 inventory reconciliation checks every address inside these prefixes.",
    },
    {
        "name": "nspm19-discovered",
        "slug": "nspm19-discovered",
        "color": "2196f3",
        "description": "Created or updated by automated discovery (orb-agent or the nmap importer).",
    },
]

CHOICE_SETS = [
    {
        "name": "nspm19-exposure",
        "description": "Whether an asset is reachable from the internet.",
        "extra_choices": [
            ["internet-facing", "Internet-facing"],
            ["internal", "Internal only"],
            ["unknown", "Unknown (needs review)"],
        ],
    },
    {
        "name": "nspm19-fips199-impact",
        "description": "FIPS 199 security categorization (overall impact level). "
        "High-impact systems are defined by FIPS 200.",
        "extra_choices": [["high", "High"], ["moderate", "Moderate"], ["low", "Low"]],
    },
    {
        "name": "nspm19-it-ot",
        "description": "Information technology or operational technology, as NSPM-19 sec. 2(a)(i) defines them.",
        "extra_choices": [["it", "IT"], ["ot", "OT"]],
    },
    {
        "name": "nspm19-risk",
        "description": "Risk rating from the agency's risk assessment.",
        "extra_choices": [
            ["critical", "Critical"],
            ["high", "High"],
            ["medium", "Medium"],
            ["low", "Low"],
        ],
    },
    {
        "name": "nspm19-remediation-status",
        "description": "Where remediation stands (NSPM-19 sec. 2(a)(ii)(A)-(C)).",
        "extra_choices": [
            ["open", "Open"],
            ["in-progress", "In progress"],
            ["remediated", "Remediated"],
            ["controls-documented", "Controls implemented and documented"],
            ["exposure-removed", "Internet exposure removed"],
            ["risk-accepted", "Risk accepted"],
        ],
    },
]

# (name, label, type, object_types, choice_set, weight, description)
CUSTOM_FIELDS = [
    (
        "nspm19_exposure",
        "Exposure",
        "select",
        [*EXPOSABLE, PREFIX],
        "nspm19-exposure",
        100,
        "Internet-facing, internal only, or unknown.",
    ),
    (
        "nspm19_exposure_justification",
        "Exposure justification",
        "longtext",
        EXPOSABLE,
        None,
        110,
        "Why internet exposure is operationally necessary (sec. 2(a)(ii)(C)).",
    ),
    (
        "nspm19_exposure_reviewed",
        "Exposure last reviewed",
        "date",
        EXPOSABLE,
        None,
        120,
        "Date someone last confirmed the exposure and its justification.",
    ),
    (
        "nspm19_system_id",
        "FISMA system ID",
        "text",
        EXPOSABLE,
        None,
        130,
        "Identifier of the information system this component belongs to (for example, from your FISMA system inventory).",
    ),
    (
        "nspm19_it_ot",
        "IT or OT",
        "select",
        ASSETS,
        "nspm19-it-ot",
        140,
        "Information technology or operational technology.",
    ),
    (
        "nspm19_fips199_impact",
        "FIPS 199 impact",
        "select",
        ASSETS,
        "nspm19-fips199-impact",
        150,
        "Security categorization of the system this asset belongs to.",
    ),
    (
        "nspm19_risk",
        "Risk rating",
        "select",
        EXPOSABLE,
        "nspm19-risk",
        160,
        "Result of the risk assessment (sec. 2(a)(ii), 2(a)(vi)).",
    ),
    (
        "nspm19_remediation_status",
        "Remediation status",
        "select",
        EXPOSABLE,
        "nspm19-remediation-status",
        170,
        "Remediate, document controls, or remove exposure.",
    ),
    (
        "nspm19_compensating_controls",
        "Controls (where remediation is not feasible)",
        "longtext",
        EXPOSABLE,
        None,
        180,
        "Controls implemented and documented when timely remediation is not operationally feasible.",
    ),
    (
        "nspm19_last_vuln_scan",
        "Last vulnerability scan",
        "date",
        ASSETS,
        None,
        190,
        "Date of the most recent deep vulnerability scan (sec. 2(a)(vii), 2(a)(viii)).",
    ),
    (
        "nspm19_validated_findings",
        "Validated critical/high findings",
        "integer",
        ASSETS,
        None,
        200,
        "Count of open, validated critical or high findings from the last scan.",
    ),
    (
        "nspm19_eol_date",
        "End of life / end of support",
        "date",
        [*ASSETS, DEVICE_TYPE, PLATFORM],
        None,
        210,
        "Vendor end-of-support date. Set it on the device type or platform, and override it per device or VM if needed.",
    ),
    (
        "nspm19_replacement_target",
        "Replacement target date",
        "date",
        ASSETS,
        None,
        220,
        "Planned date to remove or replace this outdated or end-of-life asset (sec. 2(a)(iii)).",
    ),
    (
        "nspm19_observed_ports",
        "Observed open ports",
        "json",
        [IP],
        None,
        230,
        'Open ports seen by the most recent discovery scan, for example ["tcp/443"].',
    ),
    (
        "nspm19_last_observed",
        "Last observed by discovery",
        "date",
        [IP],
        None,
        240,
        "Date discovery last saw an open port here (the nmap importer uses the scan date; the orb-agent sync records when it first saw the address or its ports changed).",
    ),
]

SAVED_FILTERS = [
    (
        "NSPM-19: internet-facing IP addresses",
        "nspm19-internet-facing-ips",
        [IP],
        {"cf_nspm19_exposure": ["internet-facing"]},
    ),
    (
        "NSPM-19: IP addresses with unknown exposure",
        "nspm19-unknown-exposure-ips",
        [IP],
        {"cf_nspm19_exposure": ["unknown"]},
    ),
    ("NSPM-19: high-impact devices", "nspm19-high-impact-devices", [DEVICE], {"cf_nspm19_fips199_impact": ["high"]}),
    ("NSPM-19: high-impact virtual machines", "nspm19-high-impact-vms", [VM], {"cf_nspm19_fips199_impact": ["high"]}),
    (
        "NSPM-19: open remediation items (devices)",
        "nspm19-open-remediation-devices",
        [DEVICE],
        {"cf_nspm19_remediation_status": ["open", "in-progress"]},
    ),
    (
        "NSPM-19: open remediation items (virtual machines)",
        "nspm19-open-remediation-vms",
        [VM],
        {"cf_nspm19_remediation_status": ["open", "in-progress"]},
    ),
]

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "export-templates"
EXPORT_TEMPLATES = [
    (
        "NSPM-19 scanner targets (one address per line)",
        [IP],
        "scanner-targets.j2",
        "text/plain",
        "txt",
        "Plain list of addresses for nmap -iL, OpenVAS/Greenbone, Nessus, or other scanners.",
    ),
    (
        "NSPM-19 scan ranges (one prefix per line)",
        [PREFIX],
        "scan-ranges.j2",
        "text/plain",
        "txt",
        "Plain list of prefixes for nmap -iL. Filter prefixes by the nspm19-agency-public tag first.",
    ),
    (
        "NSPM-19 internet-facing inventory (CSV)",
        [IP],
        "ip-inventory.csv.j2",
        "text/csv",
        "csv",
        "Inventory export with the NSPM-19 fields. Filter the IP list before you export.",
    ),
    (
        "NSPM-19 asset inventory (CSV)",
        [DEVICE, VM],
        "asset-inventory.csv.j2",
        "text/csv",
        "csv",
        "Device or VM inventory with categorization, risk, and lifecycle fields.",
    ),
]


class NetBox:
    def __init__(self, url: str, token: str, dry_run: bool, verify: bool, update: bool = False):
        self.base = url.rstrip("/") + "/api"
        scheme = "Bearer" if token.startswith("nbt_") else "Token"
        self.s = requests.Session()
        self.s.headers.update(
            {
                "Authorization": f"{scheme} {token}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )
        self.s.verify = verify
        self.dry_run = dry_run
        self.update = update
        self.changes = 0
        self.skipped: list[str] = []

    def _req(self, method: str, path: str, **kw):
        r = self.s.request(method, f"{self.base}{path}", timeout=30, **kw)
        if r.status_code >= 400:
            sys.exit(f"ERROR {method} {path}: {r.status_code} {r.text[:500]}")
        return r.json() if r.content else None

    def find(self, endpoint: str, **params):
        results = self._req("GET", endpoint, params={**params, "limit": 2})["results"]
        return results[0] if results else None

    def upsert(self, endpoint: str, lookup: dict, payload: dict, label: str):
        existing = self.find(endpoint, **lookup)
        if existing is None:
            print(f"  + create {label}")
            self.changes += 1
            if self.dry_run:
                return {"id": None, **payload}
            return self._req("POST", endpoint, json=payload)
        diff = {}
        for k, v in payload.items():
            cur = existing.get(k)
            if k in MERGE_FIELDS:
                merged = _merge(cur or [], v)
                if not _same(cur or [], merged):
                    diff[k] = merged  # additive: never removes object types or choices someone added
            elif not _same(cur, v):
                if self.update:
                    diff[k] = v
                else:
                    self.skipped.append(f"{label}: {k}")
        if diff:
            print(f"  ~ update {label}: {', '.join(sorted(diff))}")
            self.changes += 1
            if not self.dry_run:
                return self._req("PATCH", f"{endpoint}{existing['id']}/", json=diff)
        else:
            print(f"  = {label} (no change)")
        return existing


MERGE_FIELDS = {"object_types", "extra_choices"}


def _merge(current: list, wanted: list) -> list:
    """Union of two lists, keeping the existing order. Choices merge by value."""
    out = list(current)
    keys = {(c[0] if isinstance(c, list) else str(c)) for c in current}
    for w in wanted:
        if (w[0] if isinstance(w, list) else str(w)) not in keys:
            out.append(w)
    return out


def _same(current, wanted) -> bool:
    if isinstance(current, dict) and "id" in current and isinstance(wanted, int):
        return current["id"] == wanted
    if isinstance(current, dict) and "value" in current and not isinstance(wanted, dict):
        return current["value"] == wanted
    if isinstance(wanted, list) and isinstance(current, list):
        return sorted(map(str, current)) == sorted(map(str, wanted))
    return current == wanted


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default=os.environ.get("NETBOX_URL"))
    ap.add_argument("--token", default=os.environ.get("NETBOX_TOKEN"))
    ap.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    ap.add_argument(
        "--update",
        action="store_true",
        help="also overwrite labels, descriptions, and other settings that differ from the toolkit's "
        "(object types and choices are only ever added to, never removed)",
    )
    ap.add_argument("--insecure", action="store_true", help="skip TLS verification (lab use only)")
    args = ap.parse_args()
    if not args.url or not args.token:
        ap.error("set NETBOX_URL and NETBOX_TOKEN (or pass --url/--token)")

    nb = NetBox(args.url, args.token, args.dry_run, verify=not args.insecure, update=args.update)
    status = nb._req("GET", "/status/")
    print(f"Connected to NetBox {status.get('netbox-version')}{' (dry run)' if args.dry_run else ''}")

    print("Tags")
    for t in TAGS:
        nb.upsert("/extras/tags/", {"slug": t["slug"]}, t, f"tag {t['slug']}")

    print("Custom field choice sets")
    choice_ids = {}
    for cs in CHOICE_SETS:
        obj = nb.upsert("/extras/custom-field-choice-sets/", {"name": cs["name"]}, cs, f"choice set {cs['name']}")
        choice_ids[cs["name"]] = obj.get("id")

    print("Custom fields")
    for name, label, ftype, otypes, cset, weight, desc in CUSTOM_FIELDS:
        payload = {
            "name": name,
            "label": label,
            "type": ftype,
            "object_types": otypes,
            "group_name": GROUP,
            "description": desc,
            "weight": weight,
            "required": False,
            "filter_logic": "exact" if ftype in ("select", "integer", "date") else "loose",
        }
        if cset:
            payload["choice_set"] = choice_ids[cset]
        nb.upsert("/extras/custom-fields/", {"name": name}, payload, f"custom field {name}")

    print("Saved filters")
    for name, slug, otypes, params in SAVED_FILTERS:
        payload = {
            "name": name,
            "slug": slug,
            "object_types": otypes,
            "parameters": params,
            "shared": True,
            "enabled": True,
            "weight": 100,
        }
        nb.upsert("/extras/saved-filters/", {"slug": slug}, payload, f"saved filter {slug}")

    print("Export templates")
    for name, otypes, fname, mime, ext, desc in EXPORT_TEMPLATES:
        payload = {
            "name": name,
            "object_types": otypes,
            "description": desc,
            "template_code": (TEMPLATE_DIR / fname).read_text().strip(),
            "mime_type": mime,
            "file_extension": ext,
            "as_attachment": True,
        }
        nb.upsert("/extras/export-templates/", {"name": name}, payload, f"export template '{name}'")

    if nb.skipped:
        print(
            f"Left {len(nb.skipped)} setting(s) as they are because they differ from the toolkit's defaults "
            "(run with --update to overwrite them):"
        )
        for item in nb.skipped:
            print(f"  - {item}")
    print(f"Done: {nb.changes} change(s){' would be made' if args.dry_run else ''}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
