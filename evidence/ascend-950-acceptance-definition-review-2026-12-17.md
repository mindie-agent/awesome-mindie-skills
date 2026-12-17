# Ascend 950 acceptance definition review (2026-12-17)

Reviewed the [skill directory](https://github.com/GDzhu01/awesome-mindie-skills/tree/018357e288ae79a7210b97ca95ddc95c6d8fdb69/skills/ascend-950-acceptance)
maintained by GDzhu01 under CC0-1.0. Preserve the scripts and examples with SKILL.md.

The workflow compares independent inventory and observations for a single
change. The examples isolate an SFU with a stale Turbo profile, a missing
module after a bin change, and a low-power card hidden by the fleet mean.
The standard-library converter accepts CSV exports and keeps missing slots in
the expected population. It has no remote device or management API access.

Offline unit tests cover the synthetic power conversion, inventory, invalid
health, duplicate and unexpected slots, and conflicting Turbo targets.
The optional MindIE CLI is under review. The decision rules are also documented
for hosts without it. This is a definition review only. No NPU execution,
firmware transition or hardware validation is claimed.
