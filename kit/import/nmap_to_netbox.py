#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright NetBox Labs, Inc.
"""Record nmap scan results in NetBox for NSPM-19 inventory work.

Use it if you already run nmap (or a scanner that exports nmap XML), or for scans
run from outside your perimeter whose results you carry back inside your boundary
as a file. For each scanned host, it:

  * creates the IP address if NetBox doesn't have it and the scan found an open port
    (as /32 or /128, or with --mask)
  * records open ports in the "Observed open ports" custom field, replacing the ports
    previously recorded for the protocols this scan covered (TCP, UDP, or both)
  * records the scan date in "Last observed by discovery"
  * fills in dns_name from the scan's reverse lookup, if NetBox has none
  * tags the address "nspm19-discovered"
  * sets exposure to "unknown" on unassigned addresses that have no exposure yet, so they get reviewed

With -Pn, nmap reports every address as "up", so the importer only creates addresses
that have at least one open port. An address NetBox already has is updated even when
nothing is open, so closed ports clear.

It never deletes anything and never overwrites a classification someone already made.

    nmap -sS -Pn --top-ports 1000 -oX scan-tcp.xml -iL agency-public-ranges.txt
    nmap -sU -Pn -p 69,161,623,47808 -oX scan-udp.xml -iL agency-public-ranges.txt
    export NETBOX_URL=https://netbox.example.gov NETBOX_TOKEN=nbt_xxxx.yyyy
    python3 nmap_to_netbox.py scan-tcp.xml scan-udp.xml [--dry-run] [--vrf-id N]

Only scan address space your agency owns and is authorized to scan. Run nspm19_bootstrap.py first.
Requires Python 3.10+ and the "requests" package.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET  # input is your own scanner's output; don't feed it untrusted XML
from datetime import datetime, timezone

import requests

TAG = "nspm19-discovered"
DNS_OK = re.compile(r"^[a-z0-9_*]([a-z0-9_.-]*[a-z0-9_])?$")


def _date(ts):
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).date().isoformat() if ts else None


def parse(path):
    """Return (scanned protocols, hosts) from one nmap XML file."""
    root = ET.parse(path).getroot()
    scan_date = _date(root.get("start"))
    protocols = {si.get("protocol") for si in root.findall("scaninfo") if si.get("protocol")}
    hosts = []
    for host in root.findall("host"):
        status = host.find("status")
        if status is not None and status.get("state") != "up":
            continue
        addr = next((a.get("addr") for a in host.findall("address") if a.get("addrtype") in ("ipv4", "ipv6")), None)
        if not addr:
            continue
        ports = sorted(
            f"{p.get('protocol')}/{p.get('portid')}"
            for p in host.findall("ports/port")
            if p.find("state") is not None and p.find("state").get("state") == "open"
        )
        protocols.update(p.split("/")[0] for p in ports)
        hostname = next((h.get("name") for h in host.findall("hostnames/hostname") if h.get("type") == "PTR"), None)
        hosts.append(
            {
                "address": addr,
                "family": 6 if ":" in addr else 4,
                "hostname": hostname,
                "ports": ports,
                "seen": _date(host.get("endtime")) or scan_date,
            }
        )
    return protocols, hosts


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("xml", nargs="+", help="nmap XML output files (-oX)")
    ap.add_argument("--url", default=os.environ.get("NETBOX_URL"))
    ap.add_argument("--token", default=os.environ.get("NETBOX_TOKEN"))
    ap.add_argument("--vrf-id", type=int, help="VRF for new addresses (default: global)")
    ap.add_argument("--mask", type=int, help="mask length for new IPv4 addresses (default 32)")
    ap.add_argument("--no-flag", action="store_true", help="don't set exposure to 'unknown' on unclassified addresses")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--insecure", action="store_true", help="skip TLS verification (lab use only)")
    args = ap.parse_args()
    if not args.url or not args.token:
        ap.error("set NETBOX_URL and NETBOX_TOKEN (or pass --url/--token)")

    s = requests.Session()
    s.verify = not args.insecure
    scheme = "Bearer" if args.token.startswith("nbt_") else "Token"
    s.headers.update({"Authorization": f"{scheme} {args.token}", "Accept": "application/json"})
    api = args.url.rstrip("/") + "/api"

    def call(method, path, **kw):
        r = s.request(method, api + path, timeout=30, **kw)
        if r.status_code >= 400:
            sys.exit(f"ERROR {method} {path}: {r.status_code} {r.text[:400]}")
        return r.json() if r.content else None

    if not call("GET", "/extras/tags/", params={"slug": TAG})["results"]:
        sys.exit(f"Tag '{TAG}' not found. Run nspm19_bootstrap.py first.")

    created = updated = unchanged = skipped = 0
    for path in args.xml:
        protocols, hosts = parse(path)
        for h in hosts:
            params = {"address": h["address"], "vrf_id": args.vrf_id or "null"}
            found = call("GET", "/ipam/ip-addresses/", params=params)["results"]
            dns = (h["hostname"] or "").lower()
            if not found:
                if not h["ports"]:
                    skipped += 1  # nothing open: with -Pn, "up" alone doesn't mean anything is there
                    continue
                mask = 128 if h["family"] == 6 else (args.mask or 32)
                payload = {
                    "address": f"{h['address']}/{mask}",
                    "status": "active",
                    "tags": [{"slug": TAG}],
                    "description": "Found by network scan (NSPM-19 toolkit)",
                    "custom_fields": {
                        "nspm19_observed_ports": h["ports"],
                        "nspm19_last_observed": h["seen"],
                        **({} if args.no_flag else {"nspm19_exposure": "unknown"}),
                    },
                }
                if args.vrf_id:
                    payload["vrf"] = args.vrf_id
                if dns and DNS_OK.match(dns):
                    payload["dns_name"] = dns
                print(f"+ {payload['address']} {' '.join(h['ports'])}")
                created += 1
                if not args.dry_run:
                    call("POST", "/ipam/ip-addresses/", json=payload)
                continue

            ip = found[0]
            current = ip.get("custom_fields") or {}
            previous = current.get("nspm19_observed_ports") or []
            kept = [p for p in previous if p.split("/")[0] not in protocols]  # ports of protocols not scanned
            ports = sorted(set(kept) | set(h["ports"]))
            cfs = {}
            if sorted(previous) != ports:
                cfs["nspm19_observed_ports"] = ports
            if h["ports"] and current.get("nspm19_last_observed") != h["seen"]:
                cfs["nspm19_last_observed"] = h["seen"]
            if h["ports"] and not args.no_flag and not current.get("nspm19_exposure") and not ip.get("assigned_object"):
                cfs["nspm19_exposure"] = "unknown"
            patch = {"custom_fields": cfs} if cfs else {}
            if h["ports"] and TAG not in {t["slug"] for t in ip.get("tags") or []}:
                patch["tags"] = [{"id": t["id"]} for t in ip.get("tags") or []] + [{"slug": TAG}]
            if dns and not ip.get("dns_name") and DNS_OK.match(dns):
                patch["dns_name"] = dns
            if patch:
                print(f"~ {ip['address']} {' '.join(ports) or '(no open ports)'}")
                updated += 1
                if not args.dry_run:
                    call("PATCH", f"/ipam/ip-addresses/{ip['id']}/", json=patch)
            else:
                unchanged += 1
    print(
        f"{created} created, {updated} updated, {unchanged} unchanged, {skipped} skipped (no open ports)"
        f"{' (dry run: nothing written)' if args.dry_run else ''}."
    )


if __name__ == "__main__":
    main()
