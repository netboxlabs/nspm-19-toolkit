---
description: "Turn the scan scope into a monthly plan for everything that isn't high-impact, and track coverage to completion."
---

# Day 180: Everything else

**Deadline:** June 9, 2027 (sec. 2(a)(viii))

> establish and begin implementing a risk-prioritized plan to extend the vulnerability analysis described in subsection (a)(vii) of this section to non-high-impact systems, and complete that analysis within 180 days of the date of this memorandum

The memo asks you to "establish and begin implementing" the plan, not only to finish by day 180. Write it by about day 90, so at least three monthly batches fit before June 9. The plan is mostly already built. Script **4. Deep vulnerability scan scope** puts non-high-impact assets into phase 3 (internet-facing) and phase 4 (everything else), in risk order.

## Make the plan

1. Run script 4 with **All phases** and **Markdown report**. The phase counts tell you how much scanning capacity you need.
2. Plan phase 3 first. Internet-facing systems carry the most exposure.
3. Break phase 4 into monthly batches. Run script 4 with **CSV** output, which includes each asset's site and system ID, and split the rows by site or by system. Feed each month's batch to your scanner.
4. Write the plan down, because sec. 2(a)(ix) asks for "completed or planned corrective actions." A short memo listing phases, batch dates, and owners is enough.

Script 4 doesn't track batches itself. With **Only due** checked, it lists every asset not scanned recently, so use your plan's batch list to decide what to feed the scanner each month.

Script 4 targets addresses. A device or VM with no IP address recorded can't be targeted, so the script lists it as a warning in its log instead. Add its addresses, or scan it some other way and record the date.

## Track progress

Script 6, the status summary, shows "Other assets scanned in the last N days" as a count and a percentage. N defaults to 14, so for a monthly batch plan, set **Rescan after days** to cover the whole plan when you measure final coverage. Run it on a schedule, monthly or weekly, to watch coverage climb toward 100% before day 180.

## Don't lose new assets

Your inventory keeps changing while you work through the plan. Anything discovered after day 30 shows up in script 1's gap list. Once it's classified, it joins the right scan phase automatically. That's the payoff of a dynamically maintained inventory: the plan stays complete without anyone rebuilding the target list.

## Completion criteria

- [ ] A written, risk-prioritized plan exists for non-high-impact systems
- [ ] The plan was written and its first batch scanned well before June 9, 2027
- [ ] Every active asset has a recorded scan date between the start of the plan and June 9, 2027

**Next:** [Month 12: End-of-life roadmap](month-12-eol-roadmap.md)
