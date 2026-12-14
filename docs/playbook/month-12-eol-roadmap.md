---
description: "Record lifecycle dates once per model or operating system, then rank end-of-life assets for replacement."
---

# Month 12: End-of-life roadmap

**Deadline:** outdated and end-of-life systems removed or replaced as rapidly as practicable, and no later than December 11, 2027 (sec. 2(a)(iii))

> establish a prioritized roadmap to ensure that outdated or end-of-life systems are removed or replaced as rapidly as practicable, subject to the availability of appropriations, but no later than 12 months from the date of this memorandum

Build the roadmap early. Replacement needs procurement, and procurement needs lead time.

## Record lifecycle dates once, where they belong

End-of-life is usually a property of a **model** or an **operating system**, not of each device. The bootstrap adds an **End of life / end of support** field to:

- **Device types:** hardware end of support (for example, a router model)
- **Platforms:** OS or firmware end of support
- **Devices and VMs:** an override for one-off cases, like an extended support contract on a single unit

Set the date on the device type or platform, and every asset that uses it inherits it. Where both a device type and a platform have dates, the script uses whichever comes first. Vendor end-of-life notices are the source. Record the bulletin URL in the device type's comments, so the date can be traced.

!!! tip "Edge devices first"
    CISA BOD 26-02 already requires agencies to address end-of-support edge devices on their network boundaries. Those devices are also, almost by definition, internet-facing. Expect them at the top of this roadmap.

## Build the roadmap

Run script **5. End-of-life replacement roadmap**. It lists every asset that is past end of life or reaches it within the horizon you choose (12 months by default), and ranks them:

- **Priority score** = exposure weight (internet-facing 3, unknown 2, internal 1) × impact weight (high 3, moderate 2, low 1, uncategorized 2), plus 2 if already past end of life, plus 2 for critical or 1 for high risk
- **Flags:** no replacement target date, or a target date after December 11, 2027

It also lists internet-facing or high-impact assets with **no lifecycle date at all**. That's a data gap to close.

### Outdated systems without a published end-of-life date

The memo covers "outdated or end-of-life" systems. Some outdated systems have no vendor date to record: software the vendor abandoned without notice, firmware that can no longer be patched, or a homegrown system nobody maintains. For each one, set the asset's own **End of life / end of support** date to the date you judged it outdated, and record the reason in a journal entry. It then appears in the roadmap like any other end-of-life asset.

For each asset, set a **Replacement target date** and track the work with **Remediation status**. Where replacement can't happen in time, document controls. Sec. 3(d) separately calls for a federal plan for "replacing or securing through a Zero Trust architecture IT and OT systems that cannot be adequately secured through conventional patching," and your roadmap data is likely to feed it.

## Budget and appropriations

The memo makes the roadmap "subject to the availability of appropriations." Export the roadmap as CSV, and add unit counts and replacement costs per model. Because the inventory links each asset to its system and owner, the budget request can show exactly which mission systems depend on each replacement.

## Completion criteria

- [ ] Every device type and platform in use has a lifecycle date, or a note saying none is published
- [ ] Every end-of-life asset has a replacement target date on or before December 11, 2027. Where appropriations or operations prevent that, document the constraint and the controls in place, and raise it through your Action Officer.
- [ ] The roadmap is reviewed monthly
- [ ] By December 11, 2027, each asset on the roadmap is removed or replaced, or its constraint, controls, and new date are documented and reported through your Action Officer

**Next:** [Reporting to the NCD](reporting.md)
