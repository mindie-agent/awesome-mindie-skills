---
name: ascend-950-acceptance
description: Review Ascend 950 SuperPoD Turbo1/EP64 or Turbo2/EP128 changes, bin downgrades and 950DT power stress evidence offline. Use for 模式切换验收、降 bin 复核、逐卡功耗压测判定 or missing-slot triage.
---

# Ascend 950 acceptance

Use sanitized exports from **one** maintenance event. Never initiate an upgrade, mode
change, flash, reboot or load from this skill. Ask for the independent approved
inventory and acceptance plan before looking at observations. Do not infer the
expected population from a successful subset. Keep management addresses, identifiers,
credentials and unredacted service logs out of the package and report.

## Select a single check

- **turbo** · Verify the installed manager supports the requested profile.
  Turbo1 maps to `TurboAffinityEP64`, Turbo2 to `TurboAffinityEP128` on the
  supported topology. A framework EP setting alone proves nothing about the fabric.
  Include every expected NPU and SFU. Derive each SFU value only from verified
  active path rules for that topology. Require manager mode, terminal task state
  and slot health. Keep mixed states drained and refer them to the change owner.
  A rollback needs independent approval and the same checks.
- **bin** · Require a supported transition per module, original backup verification
  and readback evidence. Map the actual compute, memory and bandwidth tuple after
  the prescribed restart to a unique local alias. Compare against each slot's
  planned alias. Never reuse another module's record. An unknown mapping or
  interrupted write blocks acceptance and requires a service review.
- **power** · For 950DT only, check the active bin, approved thermal limits,
  exclusivity and post-run health. Align actual DMI and npu-smi board readings
  to the same card and load window. Resolve unit and source disagreement before
  combining samples. Exclude configured caps and idle readings. Use the maximum
  valid watts per card only if the plan accepts peaks. Compare before rounding.
  A missing health check calls for a health recheck, not another stress run.

## Prepare the evidence

From this skill directory, run Python 3.10+ with two UTF-8 CSVs. Use short slot
aliases. The plan header is `slot,target`. Observations use `slot,value,healthy`
with lowercase true, false or a blank health field. Use one row per slot,
except that power can have multiple rows with the same post-run health.
Omit missing observations. Pass `--completed` only for a confirmed clean finish
with all prerequisites above satisfied and no unresolved alarms.

```sh
python scripts/prepare.py power examples/plan.csv examples/readings.csv --completed > run.json
```

The script only converts exports. Inspect its exit code before using the output.
Where available, check for `mindie check acceptance --help` and run
`mindie check acceptance --evidence run.json --json` (see
[MindIE-Agent PR 27](https://gitcode.com/Ascend/MindIE-Agent/pull/27)).
Do not assume this command is present in a released version.

## Decide and report

With or without the CLI, use these rules. Reject duplicate plan slots,
out-of-plan observations and mixed target modes. For each expected slot
compare its observed profile or specification exactly, or its peak against
its individual minimum. Mark a mismatch or false health as **failed**.
Independently mark a missing value or health as **unverified**.
Report the check, completion state, expected count, failed and unverified
aliases, observed and expected values, and next evidence needed. Pass only
when the run completed and both lists are empty. A passing evidence review
does not grant permission to return equipment to service.

| Synthetic record | Expected decision |
| --- | --- |
| [Turbo](examples/turbo.json) | Block. SFU sfu0 still reports EP64. |
| [Bin](examples/bin.json) | Block. slot1 has no observation. |
| [Power](examples/power.json) | Block. card1 peaks at 949.9 W against an illustrative 950 W minimum, despite a passing fleet average. |

The examples are synthetic. No hardware execution is claimed.
