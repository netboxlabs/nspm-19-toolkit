---
description: "How NSPM-19 lines up with existing CISA directives, NIST standards, and the CDM program."
---

# Related federal guidance

NSPM-19 adds to what agencies already do. Several existing directives and standards ask for the same underlying capability: knowing what you have, what's exposed, and what's out of support. One well-kept inventory serves all of them. The table below is a starting map, not a crosswalk. Read each document for its actual requirements.

*Status checked December 12, 2026. Directives change, so confirm the current version at the links below.*

## CISA Binding Operational Directives

| Directive | What it's about | How the inventory helps |
| --- | --- | --- |
| [BOD 23-01: Improving Asset Visibility and Vulnerability Detection on Federal Networks](https://www.cisa.gov/news-events/directives/bod-23-01-improving-asset-visibility-and-vulnerability-detection-federal-networks) | Automated asset discovery every 7 days, covering at minimum the agency's entire IPv4 space, and vulnerability enumeration across discovered assets every 14 days | Scheduled discovery into NetBox. Scan scope from script 4. "Last observed" and "Last vulnerability scan" dates. |
| [BOD 23-02: Mitigating the Risk from Internet-Exposed Management Interfaces](https://www.cisa.gov/news-events/directives/binding-operational-directive-23-02) | Removing networked management interfaces from the internet, or protecting them | Script 3 flags management ports on network devices that face the internet |
| [BOD 26-02: Mitigating Risk From End-of-Support Edge Devices](https://www.cisa.gov/news-events/directives/bod-26-02-mitigating-risk-end-support-edge-devices) | Inventorying and decommissioning end-of-support devices on network boundaries | Lifecycle dates on device types and platforms. Script 5's roadmap. |
| [BOD 26-04: Prioritizing Security Updates Based on Risk](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk) | Risk-based prioritization of security updates. It supersedes and revokes BOD 19-02 and BOD 22-01. | Exposure, impact, and risk fields give the context to prioritize by. The internet-facing inventory identifies publicly exposed assets. |

CISA's [Known Exploited Vulnerabilities catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) remains a primary input for deciding which findings to fix first.

CISA also offers no-cost [Cyber Hygiene Services](https://www.cisa.gov/cyber-hygiene-services), including vulnerability scanning of internet-accessible assets. Compare the address space in those reports with your declared public prefixes. Anything CISA scans that you haven't declared is an inventory gap.

## Standards

| Standard | Relevance |
| --- | --- |
| [FIPS 199](https://csrc.nist.gov/pubs/fips/199/final), Standards for Security Categorization of Federal Information and Information Systems | The categorization recorded in "FIPS 199 impact" |
| [FIPS 200](https://csrc.nist.gov/pubs/fips/200/final), Minimum Security Requirements for Federal Information and Information Systems | Defines the high-impact systems that NSPM-19 sec. 2(a)(v) refers to |
| [NIST SP 800-53 Rev. 5](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | CM-8 (system component inventory), RA-3 (risk assessment), RA-5 (vulnerability monitoring and scanning), SA-22 (unsupported system components), SI-2 (flaw remediation) |
| [NIST Cybersecurity Framework 2.0](https://www.nist.gov/cyberframework) | ID.AM (asset management) and ID.RA (risk assessment) outcomes |
| [OMB M-22-09](https://www.whitehouse.gov/wp-content/uploads/2022/01/M-22-09.pdf), Moving the U.S. Government Toward Zero Trust Cybersecurity Principles | Asset inventory as a zero trust foundation. NSPM-19 sec. 3(d) also refers to securing systems "through a Zero Trust architecture." |

## Continuous Diagnostics and Mitigation (CDM)

Many agencies already report asset and vulnerability data through CISA's CDM program. NetBox doesn't replace CDM tooling. It's the network and infrastructure system of record that CDM-adjacent processes can draw on: declared address space, ownership, system boundaries, exposure decisions and their justifications, and lifecycle dates. Coordinate with your CDM team so figures reported under NSPM-19 and under CDM agree.
