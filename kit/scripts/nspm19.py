# SPDX-License-Identifier: Apache-2.0
# Copyright NetBox Labs, Inc.
"""NSPM-19 toolkit: NetBox custom scripts.

Upload this file in NetBox under Customization > Scripts > Add, or sync it
from a Git data source. Run nspm19_bootstrap.py first: these scripts read the
nspm19_* custom fields and the nspm19-agency-public tag it creates.

Except for "Sync discovered ports", every script is read-only: it reports on
what NetBox holds and writes nothing. "Sync discovered ports" writes only when
you run it with "Commit changes" checked.

Targets NetBox 4.4 or later (tested on 4.7).
"""

from __future__ import annotations

import csv
import io
import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta

from dcim.models import Device, DeviceRole
from django.db.models import Q
from extras.scripts import BooleanVar, ChoiceVar, DateVar, IntegerVar, MultiObjectVar, Script, StringVar
from ipam.models import IPAddress, Prefix, Service
from virtualization.models import VirtualMachine

name = "NSPM-19 Toolkit"

TAG_PUBLIC = "nspm19-agency-public"
TAG_DISCOVERED = "nspm19-discovered"
MEMO_DATE = date(2026, 12, 11)
EOL_ROADMAP_DEADLINE = date(2027, 12, 11)  # sec. 2(a)(iii): "no later than 12 months from the date of this memorandum"

RISK_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3, None: 4}
IMPACT_WEIGHT = {"high": 3, "moderate": 2, "low": 1, None: 2}  # uncategorized is treated as moderate until assessed
EXPOSURE_WEIGHT = {"internet-facing": 3, "unknown": 2, None: 2, "internal": 1}

# Ports that rarely need to face the internet. Category -> {mapping: label}.
RISKY_PORTS = {
    "Cleartext or legacy remote access": {
        "tcp/21": "FTP",
        "tcp/23": "Telnet",
        "udp/69": "TFTP",
        "tcp/512": "rexec",
        "tcp/513": "rlogin",
        "tcp/514": "rsh",
    },
    "Remote administration": {
        "tcp/22": "SSH",
        "tcp/3389": "RDP",
        "tcp/5900": "VNC",
        "tcp/5985": "WinRM",
        "tcp/5986": "WinRM (TLS)",
        "udp/623": "IPMI",
        "tcp/830": "NETCONF",
        "tcp/9339": "gNMI",
    },
    "Network management": {"udp/161": "SNMP", "udp/162": "SNMP trap"},
    "File sharing and directory": {
        "tcp/135": "MS-RPC",
        "tcp/139": "NetBIOS",
        "tcp/445": "SMB",
        "tcp/389": "LDAP",
        "tcp/2049": "NFS",
    },
    "Database or cache": {
        "tcp/1433": "Microsoft SQL Server",
        "tcp/1521": "Oracle",
        "tcp/3306": "MySQL",
        "tcp/5432": "PostgreSQL",
        "tcp/6379": "Redis",
        "tcp/9200": "Elasticsearch",
        "tcp/11211": "memcached",
        "tcp/27017": "MongoDB",
    },
    "Container or orchestration control plane": {
        "tcp/2375": "Docker API",
        "tcp/2376": "Docker API (TLS)",
        "tcp/2379": "etcd",
        "tcp/6443": "Kubernetes API",
        "tcp/10250": "kubelet",
    },
    "Industrial / OT protocol": {
        "tcp/102": "Siemens S7",
        "tcp/502": "Modbus",
        "tcp/1911": "Niagara Fox",
        "tcp/2404": "IEC 60870-5-104",
        "tcp/20000": "DNP3",
        "tcp/44818": "EtherNet/IP",
        "udp/47808": "BACnet",
    },
}
# Management-plane ports checked on network devices (routers, switches, firewalls, VPN concentrators).
NETWORK_MGMT_PORTS = {"tcp/22", "tcp/23", "tcp/830", "udp/161", "tcp/9339"}
# Web ports on a network device may be a legitimate service (a VPN portal, for example) or a management UI.
NETWORK_WEB_PORTS = {"tcp/80", "tcp/443", "tcp/8080", "tcp/8443"}

SERVICE_MARK = "Created by NSPM-19 toolkit from discovery results"

FORMAT_CHOICES = (("markdown", "Markdown report"), ("csv", "CSV"))


# --------------------------------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------------------------------


def cf(obj, field):
    return (getattr(obj, "custom_field_data", None) or {}).get(field)


def as_date(value):
    if not value:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def parent_of(ip):
    """Device or VM an IP address is assigned to, if any."""
    assigned = ip.assigned_object
    return getattr(assigned, "parent_object", None) if assigned else None


HAS_OWNER = any(f.name == "owner" for f in IPAddress._meta.get_fields())  # NetBox 4.5 and later


def owner_of(obj, cache=None):
    """NetBox's native Owner (4.5 and later), or None on older versions or when unset."""
    if obj is None or not HAS_OWNER or not getattr(obj, "owner_id", None):
        return None
    if cache is None:
        return obj.owner
    key = (type(obj).__name__, obj.pk)
    if key not in cache:
        cache[key] = obj.owner
    return cache[key]


def asset_exposure(obj, addrs):
    """An asset's exposure: internet-facing if it or any of its addresses is; otherwise its own value, or its addresses'."""
    own = cf(obj, "nspm19_exposure")
    values = {cf(ip, "nspm19_exposure") for ip in addrs}
    if own == "internet-facing" or "internet-facing" in values:
        return "internet-facing"
    if own:
        return own
    for value in ("unknown", "internal"):
        if value in values:
            return value
    return None


def service_mappings(svc) -> list[str]:
    """Protocol/port pairs for a service. NetBox 4.7 stores port_mappings, and earlier versions use protocol/ports."""
    mappings = getattr(svc, "port_mappings", None)
    if mappings is not None:
        return [str(m).lower() for m in mappings]
    return [f"{svc.protocol}/{p}" for p in (svc.ports or [])]


def obj_label(obj):
    return str(obj) if obj is not None else ""


def public_prefixes():
    return list(Prefix.objects.filter(tags__slug=TAG_PUBLIC).order_by("prefix"))


def public_space_q(prefixes):
    q = Q(pk__in=[])
    for p in prefixes:
        q |= Q(address__net_host_contained=str(p.prefix))
    return q


def assets():
    """All devices and VMs, active or planned."""
    devs = Device.objects.exclude(status__in=["decommissioning", "offline"]).select_related(
        "role", "device_type", "platform", "site", "primary_ip4", "primary_ip6"
    )
    vms = VirtualMachine.objects.exclude(status__in=["decommissioning", "offline"]).select_related(
        "role", "platform", "site", "primary_ip4", "primary_ip6"
    )
    return list(devs) + list(vms)


def kind(obj):
    return "VM" if isinstance(obj, VirtualMachine) else "Device"


def _assigned_prefetch():
    """Prefetch each IP's interface together with its device or VM, avoiding one query per address."""
    try:
        from dcim.models import Interface
        from django.contrib.contenttypes.prefetch import GenericPrefetch
        from virtualization.models import VMInterface
    except ImportError:  # Django < 5.0
        return "assigned_object"
    return GenericPrefetch(
        "assigned_object",
        [Interface.objects.select_related("device"), VMInterface.objects.select_related("virtual_machine")],
    )


def ip_index():
    """Map each device or VM to its IP addresses, and each IP to the ports observed or modeled on it.

    A public address with no interface of its own, whose "NAT (inside)" points to an address on a device or
    VM, belongs to that device or VM.
    """
    by_parent = defaultdict(list)
    parents = {}
    qs = IPAddress.objects.prefetch_related(_assigned_prefetch(), "tags")
    if HAS_OWNER:
        qs = qs.select_related("owner")
    ips = list(qs)
    by_pk = {ip.pk: ip for ip in ips}
    for ip in ips:
        parents[ip.pk] = parent_of(ip)
    for ip in ips:
        if parents[ip.pk] is None and ip.nat_inside_id in by_pk:
            parents[ip.pk] = parents[ip.nat_inside_id]
        parent = parents[ip.pk]
        if parent is not None:
            by_parent[(kind(parent), parent.pk)].append(ip)
    ports = defaultdict(set)
    for ip in ips:
        for m in cf(ip, "nspm19_observed_ports") or []:
            ports[ip.pk].add(str(m).lower())
    # Services the sync script created mirror the observed ports, so skip them; the observed field is current.
    for svc in Service.objects.exclude(description=SERVICE_MARK).prefetch_related("ipaddresses"):
        for ip in svc.ipaddresses.all():
            ports[ip.pk].update(service_mappings(svc))
    return ips, by_parent, ports, parents


def to_csv(rows: list[dict]) -> str:
    if not rows:
        return ""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def md_table(
    rows: list[dict], limit: int | None = None, more: str = "run again with CSV output for the full list"
) -> str:
    if not rows:
        return "_None._\n"
    shown = rows[:limit] if limit else rows
    cols = list(shown[0].keys())

    def esc(v):
        return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")

    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join(esc(r[c]) for c in cols) + " |" for r in shown]
    if limit and len(rows) > limit:
        out.append(f"\n_{len(rows) - limit} more rows: {more}._")
    return "\n".join(out) + "\n"


def pct(part, whole):
    return f"{(100 * part / whole):.0f}%" if whole else "n/a"


def header(title, provision):
    return (
        f"# {title}\n\n"
        f"_NSPM-19 {provision}. Generated from NetBox on {date.today().isoformat()}. Figures reflect what is "
        f"recorded in NetBox. Handle this output according to its sensitivity (NSPM-19 sec. 2(b))._\n\n"
    )


# --------------------------------------------------------------------------------------------------
# Shared analyses (used by several scripts and by the status summary)
# --------------------------------------------------------------------------------------------------


def analyze_inventory(review_max_age_days: int):
    prefixes = public_prefixes()
    ips, _by_parent, ports, parents = ip_index()
    public_ids = set(IPAddress.objects.filter(public_space_q(prefixes)).values_list("pk", flat=True))
    stale_before = date.today() - timedelta(days=review_max_age_days)
    owner_cache = {}
    rows = []
    for ip in ips:
        exposure = cf(ip, "nspm19_exposure")
        parent = parents[ip.pk]
        parent_exposure = cf(parent, "nspm19_exposure") if parent else None
        in_public = ip.pk in public_ids
        is_primary_of_facing = parent_exposure == "internet-facing" and ip.pk in (
            getattr(parent, "primary_ip4_id", None),
            getattr(parent, "primary_ip6_id", None),
        )
        if not (in_public or exposure == "internet-facing" or is_primary_of_facing):
            continue
        effective = exposure
        if (
            exposure in (None, "unknown")
            and parent_exposure == "internet-facing"
            and (in_public or is_primary_of_facing)
        ):
            effective = "internet-facing"  # an internet-facing asset's public or primary address faces the internet
        # Scripts 2 and 4 to 6 read the system ID from the device or VM, so that's where it must be.
        parent_system_id = cf(parent, "nspm19_system_id") if parent else None
        system_id = parent_system_id or cf(ip, "nspm19_system_id")
        justification = cf(ip, "nspm19_exposure_justification") or (
            cf(parent, "nspm19_exposure_justification") if parent else None
        )
        reviewed = as_date(cf(ip, "nspm19_exposure_reviewed")) or (
            as_date(cf(parent, "nspm19_exposure_reviewed")) if parent else None
        )
        owner = owner_of(ip) or owner_of(parent, owner_cache)
        gaps = []
        if effective is None:
            gaps.append("exposure not classified")
        elif effective == "unknown":
            gaps.append("exposure unknown")
        if effective != "internal":
            if parent is None:
                gaps.append("not linked to a device or VM")
                if not system_id:
                    gaps.append("no system ID")
            elif not parent_system_id:
                gaps.append("no system ID on device or VM")
            if HAS_OWNER and owner is None:
                gaps.append("no owner")
            if parent is not None and not cf(parent, "nspm19_it_ot"):
                gaps.append("IT/OT not set")
        if effective == "internet-facing":
            if not justification:
                gaps.append("no exposure justification")
            if reviewed is None:
                gaps.append("exposure never reviewed")
            elif reviewed < stale_before:
                gaps.append(f"stale exposure review (over {review_max_age_days} days)")
            if not in_public:
                gaps.append("outside declared public space")
        rows.append(
            {
                "address": str(ip.address),
                "dns_name": ip.dns_name,
                "assigned_to": obj_label(parent),
                "system_id": system_id or "",
                "owner": obj_label(owner),
                "it_ot": (cf(parent, "nspm19_it_ot") if parent else "") or "",
                "exposure": effective or "",
                "justification": justification or "",
                "reviewed": reviewed.isoformat() if reviewed else "",
                "ports": " ".join(sorted(ports.get(ip.pk, ()))),
                "last_observed": cf(ip, "nspm19_last_observed") or "",
                "discovered": "yes" if any(t.slug == TAG_DISCOVERED for t in ip.tags.all()) else "",
                "in_declared_space": "yes" if in_public else "no",
                "gaps": "; ".join(gaps),
                "_ip": ip,
                "_parent": parent,
            }
        )
    return prefixes, rows


def effective_eol(obj):
    """The asset's own date if set; otherwise the earlier of its device type's and platform's dates."""
    own = as_date(cf(obj, "nspm19_eol_date"))
    if own:
        return own, "asset"
    candidates = []
    dtype = getattr(obj, "device_type", None)
    if dtype is not None and (dt := as_date(cf(dtype, "nspm19_eol_date"))):
        candidates.append((dt, "device type"))
    if obj.platform is not None and (pf := as_date(cf(obj.platform, "nspm19_eol_date"))):
        candidates.append((pf, "platform"))
    return min(candidates) if candidates else (None, "")


def analyze_eol(horizon_months: int, deadline: date):
    today = date.today()
    horizon = today + timedelta(days=round(horizon_months * 30.44))
    _ips, by_parent, _ports, _parents = ip_index()
    roadmap, unknown = [], []
    for obj in assets():
        eol, source = effective_eol(obj)
        exposure = asset_exposure(obj, by_parent.get((kind(obj), obj.pk), []))
        impact = cf(obj, "nspm19_fips199_impact")
        if eol is None:
            if exposure == "internet-facing" or impact == "high":
                unknown.append(
                    {
                        "asset": str(obj),
                        "type": kind(obj),
                        "exposure": exposure or "",
                        "fips199_impact": impact or "",
                        "system_id": cf(obj, "nspm19_system_id") or "",
                    }
                )
            continue
        if eol > horizon:
            continue
        risk = cf(obj, "nspm19_risk")
        score = EXPOSURE_WEIGHT.get(exposure, 2) * IMPACT_WEIGHT.get(impact, 2)
        score += 2 if eol <= today else 0
        score += {"critical": 2, "high": 1}.get(risk, 0)
        target = as_date(cf(obj, "nspm19_replacement_target"))
        flags = []
        if target is None:
            flags.append("no replacement target date")
        elif target > deadline:
            flags.append(f"target after {deadline.isoformat()}")
        roadmap.append(
            {
                "priority_score": score,
                "asset": str(obj),
                "type": kind(obj),
                "model_or_platform": str(getattr(obj, "device_type", None) or obj.platform or ""),
                "eol": eol.isoformat(),
                "eol_source": source,
                "status": "past end of life" if eol <= today else "reaches end of life within horizon",
                "exposure": exposure or "",
                "fips199_impact": impact or "",
                "risk": risk or "",
                "replacement_target": target.isoformat() if target else "",
                "flags": "; ".join(flags),
            }
        )
    roadmap.sort(key=lambda r: (-r["priority_score"], r["eol"]))
    return roadmap, unknown


# --------------------------------------------------------------------------------------------------
# Scripts
# --------------------------------------------------------------------------------------------------


class SyncDiscoveredPorts(Script):
    """Turn orb-agent network discovery results into NSPM-19 inventory data."""

    class Meta:
        name = "0. Sync discovered ports"
        description = (
            "Reads the open ports orb-agent network discovery records in each IP address's comments "
            "and copies them to the 'Observed open ports' field. Optionally models them as Services "
            "on the device or VM. Flags newly discovered addresses in declared public space as "
            "'unknown' exposure so they get reviewed."
        )
        commit_default = False
        scheduling_enabled = True

    create_services = BooleanVar(
        description="Create a Service for each open port on addresses assigned to a device or VM", default=True
    )
    flag_unclassified = BooleanVar(
        description="Set exposure to 'unknown' on unclassified addresses in declared public space", default=True
    )

    def run(self, data, commit):
        has_mappings = any(f.name == "port_mappings" for f in Service._meta.get_fields())
        public_ids = set(IPAddress.objects.filter(public_space_q(public_prefixes())).values_list("pk", flat=True))
        updated = services_created = services_removed = flagged = parsed = 0
        for ip in IPAddress.objects.exclude(comments="").prefetch_related(_assigned_prefetch()):
            try:
                meta = json.loads(ip.comments)
            except (ValueError, TypeError):
                continue
            if not isinstance(meta, dict) or "ports" not in meta:
                continue
            parsed += 1
            open_ports = sorted(
                {
                    f"{p.get('protocol', 'tcp')}/{int(p['number'])}"
                    for p in meta.get("ports") or []
                    if p.get("state", "open") == "open" and "number" in p
                }
            )
            # Separate TCP and UDP policies each rewrite the comments, so only replace the protocols this
            # result covers and keep the rest.
            scanned = {p.get("protocol", "tcp") for p in meta.get("ports") or [] if "number" in p}
            previous = [str(m).lower() for m in cf(ip, "nspm19_observed_ports") or []]
            observed = sorted({m for m in previous if m.split("/")[0] not in scanned} | set(open_ports))
            names = {
                f"{p.get('protocol', 'tcp')}/{int(p['number'])}": p.get("service") or ""
                for p in meta.get("ports") or []
                if "number" in p
            }
            changes = {}
            # orb-agent's metadata carries no scan time, so record the date this script first sees the address
            # or sees its open ports change. (The nmap importer records each scan's own date instead.)
            if sorted(previous) != observed:
                changes["nspm19_observed_ports"] = observed
                changes["nspm19_last_observed"] = date.today().isoformat()
            elif not cf(ip, "nspm19_last_observed"):
                changes["nspm19_last_observed"] = date.today().isoformat()
            parent = parent_of(ip)
            parent_classified = parent is not None and cf(parent, "nspm19_exposure")
            if (
                data["flag_unclassified"]
                and ip.pk in public_ids
                and not cf(ip, "nspm19_exposure")
                and not parent_classified
            ):
                changes["nspm19_exposure"] = "unknown"
                flagged += 1
            if changes:
                ip.snapshot()
                ip.custom_field_data.update(changes)
                ip.full_clean()
                ip.save()
                updated += 1
            if data["create_services"] and parent is not None:
                made, gone = self._sync_services(ip, parent, observed, names, has_mappings)
                services_created += made
                services_removed += gone
        self.log_success(
            f"Parsed discovery results on {parsed} address(es); updated {updated}; "
            f"flagged {flagged} for exposure review; created {services_created} and removed "
            f"{services_removed} toolkit-created service(s)."
        )
        if not parsed:
            self.log_warning(
                "No orb-agent scan metadata found in IP comments. Check that the network_discovery "
                "policy keeps options.emit_scan_metadata on (the default) and sets no defaults.comments."
            )
        return ""

    def _sync_services(self, ip, parent, open_ports, names, has_mappings):
        """Model open ports as Services on the parent, and retire toolkit-created ones whose port has closed."""
        created = removed = 0
        existing = list(
            Service.objects.filter(
                parent_object_id=parent.pk, parent_object_type__model=parent._meta.model_name
            ).prefetch_related("ipaddresses")
        )
        for svc in existing:
            if svc.description != SERVICE_MARK or not set(service_mappings(svc)).isdisjoint(open_ports):
                continue
            if any(a.pk == ip.pk for a in svc.ipaddresses.all()):
                svc.ipaddresses.remove(ip)
                if not svc.ipaddresses.exists():
                    self.log_info(f"Removed service {svc.name} on {parent}: port no longer open", parent)
                    svc.delete()
                    removed += 1
        existing = [s for s in existing if s.pk is not None]
        for mapping in open_ports:
            svc = next((s for s in existing if mapping in service_mappings(s)), None)
            if svc is None:
                proto, port = mapping.split("/")
                svc = Service(parent=parent, name=(names.get(mapping) or proto) + f"-{port}", description=SERVICE_MARK)
                if has_mappings:
                    svc.port_mappings = [mapping]
                else:
                    svc.protocol, svc.ports = proto, [int(port)]
                svc.full_clean()
                svc.save()
                existing.append(svc)
                created += 1
                self.log_info(f"Created service {svc.name} on {parent}", svc)
            if not svc.ipaddresses.filter(pk=ip.pk).exists():
                svc.ipaddresses.add(ip)
        return created, removed


class InternetFacingInventory(Script):
    class Meta:
        name = "1. Internet-facing inventory and gaps"
        description = (
            "NSPM-19 sec. 2(a)(i). Lists every address in declared public space or marked "
            "internet-facing, with its device or VM, system ID, owner, exposure, observed ports, and inventory gaps."
        )
        commit_default = False
        scheduling_enabled = True

    review_max_age_days = IntegerVar(
        description="An exposure review older than this many days counts as stale", default=90, min_value=1
    )
    output_format = ChoiceVar(choices=FORMAT_CHOICES, default="markdown")

    def run(self, data, commit):
        prefixes, rows = analyze_inventory(data["review_max_age_days"])
        if not prefixes:
            self.log_failure(
                f"No prefixes are tagged '{TAG_PUBLIC}'. Record your agency's registered public "
                "address space as prefixes and tag them, then run this again."
            )
        for r in rows:
            if r["gaps"]:
                self.log_warning(f"{r['address']}: {r['gaps']}", r["_ip"])
        clean = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
        if data["output_format"] == "csv":
            return to_csv(clean)
        return self._markdown(prefixes, clean)

    @staticmethod
    def _markdown(prefixes, rows):
        facing = [r for r in rows if r["exposure"] == "internet-facing"]
        classified = [r for r in rows if r["exposure"] in ("internet-facing", "internal")]
        owned = [r for r in facing if r["system_id"]]
        gap_counts = Counter(g.split(" (")[0] for r in rows for g in r["gaps"].split("; ") if g)
        out = header("Internet-facing inventory", "sec. 2(a)(i)")
        out += "## Declared public address space\n\n"
        out += md_table(
            [
                {"prefix": str(p.prefix), "vrf": obj_label(p.vrf) or "global", "description": p.description}
                for p in prefixes
            ]
        )
        out += "\n## Coverage\n\n"
        out += md_table(
            [
                {"measure": "Addresses in scope (declared space or marked internet-facing)", "value": len(rows)},
                {
                    "measure": "Exposure classified (internet-facing or internal)",
                    "value": f"{len(classified)} ({pct(len(classified), len(rows))})",
                },
                {"measure": "Internet-facing addresses", "value": len(facing)},
                {
                    "measure": "Internet-facing with a system ID",
                    "value": f"{len(owned)} ({pct(len(owned), len(facing))})",
                },
                {
                    "measure": "Addresses with no open inventory gaps",
                    "value": f"{sum(1 for r in rows if not r['gaps'])} ({pct(sum(1 for r in rows if not r['gaps']), len(rows))})",
                },
            ]
        )
        out += "\n## Gaps by type\n\n"
        out += md_table([{"gap": g, "addresses": n} for g, n in gap_counts.most_common()])
        out += "\n## Addresses with gaps\n\n"
        cols = ("address", "assigned_to", "system_id", "exposure", "ports", "gaps")
        out += md_table([{c: r[c] for c in cols} for r in rows if r["gaps"]], limit=100)
        return out


class HighImpactRegister(Script):
    class Meta:
        name = "2. High-impact system register"
        description = (
            "NSPM-19 sec. 2(a)(v) and (vi). Lists high-impact (FIPS 199/200) assets and their risk "
            "assessment status, plus internet-facing assets that have no categorization yet."
        )
        commit_default = False
        scheduling_enabled = True

    output_format = ChoiceVar(choices=FORMAT_CHOICES, default="markdown")

    def run(self, data, commit):
        all_assets = assets()
        _ips, by_parent, _ports, _parents = ip_index()
        high = []
        uncategorized = []
        systems = defaultdict(set)
        for obj in all_assets:
            impact = cf(obj, "nspm19_fips199_impact")
            sid = cf(obj, "nspm19_system_id")
            if sid:
                systems[sid].add(impact or "uncategorized")
            row = {
                "asset": str(obj),
                "type": kind(obj),
                "system_id": sid or "",
                "it_ot": cf(obj, "nspm19_it_ot") or "",
                "exposure": asset_exposure(obj, by_parent.get((kind(obj), obj.pk), [])) or "",
                "risk": cf(obj, "nspm19_risk") or "",
                "remediation_status": cf(obj, "nspm19_remediation_status") or "",
                "last_vuln_scan": cf(obj, "nspm19_last_vuln_scan") or "",
                "validated_findings": cf(obj, "nspm19_validated_findings") or 0,
            }
            if impact == "high":
                if not row["risk"]:
                    self.log_warning(f"{obj}: high-impact but no risk rating recorded", obj)
                high.append(row)
            elif impact is None and row["exposure"] in ("internet-facing", "unknown"):
                self.log_warning(f"{obj}: {row['exposure']} but not categorized", obj)
                uncategorized.append(row)
        high.sort(key=lambda r: (RISK_ORDER.get(r["risk"] or None, 4), r["system_id"], r["asset"]))
        mixed = [
            {"system_id": s, "categorizations seen": ", ".join(sorted(v))}
            for s, v in sorted(systems.items())
            if len(v) > 1
        ]
        if data["output_format"] == "csv":
            return to_csv(
                [{"register": "high-impact", **r} for r in high]
                + [{"register": "needs-categorization", **r} for r in uncategorized]
            )
        assessed = sum(1 for r in high if r["risk"])
        out = header("High-impact system register", "sec. 2(a)(v) and 2(a)(vi)")
        out += md_table(
            [
                {"measure": "High-impact assets", "value": len(high)},
                {
                    "measure": "High-impact assets with a risk rating",
                    "value": f"{assessed} ({pct(assessed, len(high))})",
                },
                {
                    "measure": "High-impact systems (distinct system IDs)",
                    "value": len({r["system_id"] for r in high if r["system_id"]}),
                },
                {
                    "measure": "Internet-facing or unknown-exposure assets not yet categorized",
                    "value": len(uncategorized),
                },
            ]
        )
        out += "\n## High-impact assets\n\n" + md_table(high, limit=200)
        out += "\n## Needs categorization (internet-facing or unknown exposure)\n\n" + md_table(
            uncategorized, limit=200
        )
        out += (
            "\n## Systems with inconsistent categorization\n\n"
            "_Components of one system usually share the system's overall categorization. Check these._\n\n"
        )
        out += md_table(mixed)
        return out


class ExposureReview(Script):
    class Meta:
        name = "3. Internet exposure review"
        description = (
            "NSPM-19 sec. 2(a)(ii)(C). Flags internet-facing addresses with exposure that is rarely "
            "operationally necessary (management, database, OT, or legacy protocols) or that has no "
            "documented justification."
        )
        commit_default = False
        scheduling_enabled = True

    network_device_roles = MultiObjectVar(
        model=DeviceRole,
        required=False,
        description="Device roles that are network infrastructure (routers, switches, firewalls, VPN). Their "
        "management interfaces should not be reachable from the internet (see CISA BOD 23-02).",
    )
    output_format = ChoiceVar(choices=FORMAT_CHOICES, default="markdown")

    def run(self, data, commit):
        _prefixes, rows = analyze_inventory(review_max_age_days=36500)
        net_roles = {r.pk for r in data.get("network_device_roles") or []}
        lookup = {m: (cat, label) for cat, ports in RISKY_PORTS.items() for m, label in ports.items()}
        findings = []
        for r in rows:
            if r["exposure"] == "internal":
                continue
            parent = r["_parent"]
            ports = r["ports"].split() if r["ports"] else []
            is_net_device = isinstance(parent, Device) and parent.role_id in net_roles

            def add(severity, finding, action, port="", r=r):
                findings.append(
                    {
                        "severity": severity,
                        "address": r["address"],
                        "assigned_to": r["assigned_to"],
                        "system_id": r["system_id"],
                        "exposure": r["exposure"] or "unclassified",
                        "port": port,
                        "finding": finding,
                        "recommended_action": action,
                    }
                )

            for port in ports:
                if is_net_device and port in NETWORK_MGMT_PORTS:
                    add(
                        "high",
                        "Network device management interface reachable from the internet",
                        "Remove internet exposure; manage from a separate management network (CISA BOD 23-02).",
                        port,
                    )
                elif is_net_device and port in NETWORK_WEB_PORTS:
                    add(
                        "medium",
                        "Web port open on a network device: confirm it is a service, not the management interface",
                        "If it is the management interface, remove internet exposure (CISA BOD 23-02). If it is a "
                        "service, such as a VPN portal, document the justification.",
                        port,
                    )
                elif port in lookup:
                    cat, label = lookup[port]
                    add(
                        "high",
                        f"{cat}: {label}",
                        "Remove internet exposure unless operationally necessary; if it must stay, restrict "
                        "sources and document the justification and controls.",
                        port,
                    )
            if r["exposure"] == "internet-facing" and not r["justification"]:
                add(
                    "medium",
                    "Internet-facing with no documented justification",
                    "Document why exposure is operationally necessary, or remove it.",
                )
            if r["exposure"] in ("", "unknown") and ports:
                add(
                    "medium",
                    "Open ports observed on an address whose exposure is unclassified",
                    "Classify exposure and assign an owner.",
                )
        findings.sort(key=lambda f: (f["severity"] != "high", f["address"], f["port"]))
        for f in findings:
            if f["severity"] == "high":
                self.log_warning(f"{f['address']} {f['port']}: {f['finding']}")
        if data["output_format"] == "csv":
            return to_csv(findings)
        out = header("Internet exposure review", "sec. 2(a)(ii)(C)")
        sev = Counter(f["severity"] for f in findings)
        out += f"**{len(findings)} finding(s):** {sev.get('high', 0)} high, {sev.get('medium', 0)} medium.\n\n"
        if not net_roles:
            out += (
                "_Tip: pick your network device roles when running this report to check for exposed "
                "management interfaces on routers, switches, and firewalls._\n\n"
            )
        out += md_table(findings, limit=200)
        return out


class DeepScanScope(Script):
    class Meta:
        name = "4. Deep vulnerability scan scope"
        description = (
            "NSPM-19 sec. 2(a)(vii) and (viii). Builds risk-prioritized scan target lists: high-impact "
            "internet-facing first, then high-impact, then other internet-facing, then everything else."
        )
        commit_default = False
        scheduling_enabled = True

    phase = ChoiceVar(
        choices=(
            ("all", "All phases"),
            ("1", "Phase 1: high-impact and internet-facing"),
            ("2", "Phase 2: other high-impact"),
            ("3", "Phase 3: other internet-facing"),
            ("4", "Phase 4: all remaining assets (sec. 2(a)(viii))"),
        ),
        default="all",
    )
    rescan_after_days = IntegerVar(
        description="An asset is due if its last scan is older than this (BOD 23-01 sets a 14-day enumeration cycle)",
        default=14,
        min_value=1,
    )
    only_due = BooleanVar(description="Only include assets that are due for a scan", default=True)
    output_format = ChoiceVar(
        choices=(("targets", "Target list (one address per line)"), ("csv", "CSV"), ("markdown", "Markdown report")),
        default="markdown",
    )

    def run(self, data, commit):
        _ips, by_parent, _ports, _parents = ip_index()
        due_before = date.today() - timedelta(days=data["rescan_after_days"])
        rows = []
        for obj in assets():
            impact = cf(obj, "nspm19_fips199_impact")
            addrs = by_parent.get((kind(obj), obj.pk), [])
            facing = asset_exposure(obj, addrs) == "internet-facing"
            phase = 1 if impact == "high" and facing else 2 if impact == "high" else 3 if facing else 4
            last = as_date(cf(obj, "nspm19_last_vuln_scan"))
            due = last is None or last < due_before
            if not addrs:
                self.log_warning(f"{obj}: no IP addresses recorded, so it cannot be targeted", obj)
                continue
            for ip in addrs:
                rows.append(
                    {
                        "phase": phase,
                        "address": str(ip.address.ip),
                        "asset": str(obj),
                        "type": kind(obj),
                        "site": obj_label(obj.site),
                        "system_id": cf(obj, "nspm19_system_id") or "",
                        "fips199_impact": impact or "",
                        "internet_facing": "yes" if facing else "",
                        "risk": cf(obj, "nspm19_risk") or "",
                        "validated_findings": cf(obj, "nspm19_validated_findings") or 0,
                        "last_vuln_scan": last.isoformat() if last else "never",
                        "due": "yes" if due else "",
                    }
                )
        if data["phase"] != "all":
            rows = [r for r in rows if r["phase"] == int(data["phase"])]
        if data["only_due"]:
            rows = [r for r in rows if r["due"]]
        rows.sort(
            key=lambda r: (
                r["phase"],
                RISK_ORDER.get(r["risk"] or None, 4),
                -int(r["validated_findings"]),
                r["last_vuln_scan"] != "never",
                r["last_vuln_scan"],
                r["address"],
            )
        )
        self.log_success(f"{len(rows)} target address(es) selected.")
        if data["output_format"] == "targets":
            return "\n".join(dict.fromkeys(r["address"] for r in rows)) + "\n"
        if data["output_format"] == "csv":
            return to_csv(rows)
        out = header("Deep vulnerability scan scope", "sec. 2(a)(vii) and 2(a)(viii)")
        counts = Counter(r["phase"] for r in rows)
        out += md_table([{"phase": p, "target addresses": counts.get(p, 0)} for p in (1, 2, 3, 4)])
        out += (
            "\n_Use the 'Target list' output to feed your scanner. After each scan, record the scan date and "
            "the count of validated critical or high findings on the asset (bulk edit or CSV import)._\n\n"
        )
        out += md_table(rows, limit=200)
        return out


class EolRoadmap(Script):
    class Meta:
        name = "5. End-of-life replacement roadmap"
        description = (
            "NSPM-19 sec. 2(a)(iii). Ranks outdated and end-of-life assets by exposure, impact, and risk, "
            "and flags missing or late replacement target dates."
        )
        commit_default = False
        scheduling_enabled = True

    horizon_months = IntegerVar(
        description="Include assets that reach end of life within this many months", default=12, min_value=0
    )
    roadmap_deadline = DateVar(
        description="Latest acceptable replacement target date "
        "(sec. 2(a)(iii): no later than 12 months from the memo date)",
        required=False,
    )
    output_format = ChoiceVar(choices=FORMAT_CHOICES, default="markdown")

    def run(self, data, commit):
        deadline = data.get("roadmap_deadline") or EOL_ROADMAP_DEADLINE
        roadmap, unknown = analyze_eol(data["horizon_months"], deadline)
        for r in roadmap:
            if r["flags"]:
                self.log_warning(f"{r['asset']}: {r['flags']}")
        if data["output_format"] == "csv":
            return to_csv(roadmap)
        out = header("End-of-life replacement roadmap", "sec. 2(a)(iii)")
        past = sum(1 for r in roadmap if r["status"] == "past end of life")
        no_target = sum(1 for r in roadmap if "no replacement target" in r["flags"])
        late = sum(1 for r in roadmap if "target after" in r["flags"])
        out += md_table(
            [
                {"measure": "Assets past end of life", "value": past},
                {
                    "measure": f"Assets reaching end of life within {data['horizon_months']} months",
                    "value": len(roadmap) - past,
                },
                {"measure": "Without a replacement target date", "value": no_target},
                {"measure": f"Target date after {deadline.isoformat()}", "value": late},
                {
                    "measure": "Internet-facing or high-impact assets with no lifecycle date recorded",
                    "value": len(unknown),
                },
            ]
        )
        out += (
            "\n_Priority score = exposure weight x impact weight, plus 2 if already past end of life and up to "
            "2 for critical or high risk. Higher scores come first._\n\n"
        )
        out += "## Roadmap\n\n" + md_table(roadmap, limit=200)
        out += "\n## Lifecycle date missing (internet-facing or high-impact)\n\n" + md_table(unknown, limit=200)
        return out


class StatusSummary(Script):
    class Meta:
        name = "6. Status summary for the Action Officer"
        description = (
            "NSPM-19 sec. 2(a)(iv) and 2(a)(ix). Drafts a written summary of inventory coverage and gaps, "
            "risk-assessment results, validated vulnerabilities, and completed or planned corrective "
            "actions, from what is recorded in NetBox."
        )
        commit_default = False
        scheduling_enabled = True

    agency_name = StringVar(required=False, description="Shown in the report title")
    marking = StringVar(
        required=False,
        default="DRAFT - apply your agency's required marking before release",
        description="Banner printed at the top and bottom of the report (NSPM-19 sec. 2(b))",
    )
    review_max_age_days = IntegerVar(
        default=90, min_value=1, description="An exposure review older than this many days counts as stale"
    )
    rescan_after_days = IntegerVar(default=14, min_value=1, description="A scan older than this counts as stale")

    def run(self, data, commit):
        today = date.today()
        marking = data.get("marking") or ""
        prefixes, inv = analyze_inventory(data["review_max_age_days"])
        roadmap, eol_unknown = analyze_eol(12, EOL_ROADMAP_DEADLINE)
        all_assets = assets()
        _ips, by_parent, _ports, _parents = ip_index()
        facing_assets = [
            a for a in all_assets if asset_exposure(a, by_parent.get((kind(a), a.pk), [])) == "internet-facing"
        ]
        high = [a for a in all_assets if cf(a, "nspm19_fips199_impact") == "high"]
        other = [a for a in all_assets if a not in high]
        unrated = [a for a in facing_assets if not cf(a, "nspm19_risk")]
        stale = today - timedelta(days=data["rescan_after_days"])

        def scanned(objs):
            return sum(1 for o in objs if (d := as_date(cf(o, "nspm19_last_vuln_scan"))) and d >= stale)

        def dist(objs, field, order):
            c = Counter(cf(o, field) or "not recorded" for o in objs)
            return ", ".join(f"{k}: {c[k]}" for k in [*order, "not recorded"] if c.get(k))

        facing_ips = [r for r in inv if r["exposure"] == "internet-facing"]
        gaps = Counter(g.split(" (")[0] for r in inv for g in r["gaps"].split("; ") if g)
        findings_total = sum(int(cf(a, "nspm19_validated_findings") or 0) for a in all_assets)
        with_findings = [a for a in all_assets if int(cf(a, "nspm19_validated_findings") or 0) > 0]
        statuses = ["open", "in-progress", "remediated", "controls-documented", "exposure-removed", "risk-accepted"]
        tracked = facing_assets + [a for a in high if a not in facing_assets]
        upcoming = sorted(
            (
                (as_date(cf(a, "nspm19_replacement_target")), a)
                for a in all_assets
                if as_date(cf(a, "nspm19_replacement_target")) and as_date(cf(a, "nspm19_replacement_target")) >= today
            ),
            key=lambda t: t[0],
        )[:25]

        title = "NSPM-19 status summary" + (f": {data['agency_name']}" if data.get("agency_name") else "")
        out = f"**{marking}**\n\n" if marking else ""
        out += f"# {title}\n\n"
        out += (
            f"_Prepared {today.isoformat()} from the agency's NetBox inventory for delivery through the Action "
            f"Officer (NSPM-19 sec. 2(a)(iv), 2(a)(ix), 6(b)). Day {(today - MEMO_DATE).days} after the "
            f"memorandum. Figures reflect what is recorded in NetBox; review before release._\n\n"
        )
        out += "## 1. Inventory coverage and gaps\n\n"
        out += md_table(
            [
                {"measure": "Declared public prefixes", "value": len(prefixes)},
                {"measure": "Addresses in scope", "value": len(inv)},
                {"measure": "Internet-facing addresses", "value": len(facing_ips)},
                {"measure": "Internet-facing devices and VMs", "value": len(facing_assets)},
                {
                    "measure": "IT / OT split (internet-facing assets)",
                    "value": dist(facing_assets, "nspm19_it_ot", ["it", "ot"]),
                },
                {
                    "measure": "Addresses with no open inventory gaps",
                    "value": f"{sum(1 for r in inv if not r['gaps'])} ({pct(sum(1 for r in inv if not r['gaps']), len(inv))})",
                },
            ]
        )
        out += "\nOpen gaps: " + (", ".join(f"{g} ({n})" for g, n in gaps.most_common()) or "none recorded") + ".\n\n"
        out += "## 2. Risk-assessment results\n\n"
        out += md_table(
            [
                {
                    "population": "Internet-facing assets",
                    "count": len(facing_assets),
                    "risk ratings": dist(facing_assets, "nspm19_risk", ["critical", "high", "medium", "low"]),
                },
                {
                    "population": "High-impact assets",
                    "count": len(high),
                    "risk ratings": dist(high, "nspm19_risk", ["critical", "high", "medium", "low"]),
                },
            ]
        )
        if unrated:
            out += "\nInternet-facing assets with no risk rating yet:\n\n"
            out += md_table(
                [
                    {"asset": str(a), "type": kind(a), "system_id": cf(a, "nspm19_system_id") or ""}
                    for a in sorted(unrated, key=str)
                ],
                limit=25,
                more="export devices and VMs with the NSPM-19 asset inventory template for the full list",
            )
        out += "\n## 3. Validated vulnerabilities\n\n"
        out += md_table(
            [
                {"measure": "Open validated critical/high findings (sum across assets)", "value": findings_total},
                {"measure": "Assets with open validated critical/high findings", "value": len(with_findings)},
                {
                    "measure": f"High-impact assets scanned in the last {data['rescan_after_days']} days",
                    "value": f"{scanned(high)} of {len(high)} ({pct(scanned(high), len(high))})",
                },
                {
                    "measure": f"Other assets scanned in the last {data['rescan_after_days']} days",
                    "value": f"{scanned(other)} of {len(other)} ({pct(scanned(other), len(other))})",
                },
            ]
        )
        out += "\n## 4. Completed and planned corrective actions\n\n"
        out += (
            "Remediation status, internet-facing and high-impact assets: "
            + (dist(tracked, "nspm19_remediation_status", statuses) or "none recorded")
            + ".\n\n"
        )
        out += md_table(
            [
                {
                    "measure": "Assets past end of life",
                    "value": sum(1 for r in roadmap if r["status"] == "past end of life"),
                },
                {
                    "measure": "Reaching end of life in the next 12 months",
                    "value": sum(1 for r in roadmap if r["status"] != "past end of life"),
                },
                {
                    "measure": "End-of-life assets without a replacement target",
                    "value": sum(1 for r in roadmap if "no replacement" in r["flags"]),
                },
                {"measure": "Internet-facing or high-impact assets with no lifecycle date", "value": len(eol_unknown)},
            ]
        )
        out += "\n### Planned milestones (next replacement targets)\n\n"
        out += md_table(
            [
                {
                    "target date": d.isoformat(),
                    "asset": str(a),
                    "system_id": cf(a, "nspm19_system_id") or "",
                    "status": cf(a, "nspm19_remediation_status") or "",
                }
                for d, a in upcoming
            ]
        )
        if marking:
            out += f"\n**{marking}**\n"
        self.log_success(
            "Summary drafted. Review it, apply your agency's marking, and route it through your Action Officer."
        )
        return out
