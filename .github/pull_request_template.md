## What changed

<!-- One paragraph. What is different, and why. -->

## Task and evidence

| Field | Value |
|---|---|
| Task ID(s) | `T-0xx` |
| Owner / worker | |
| Evidence | path / commit / run ID / reference number |
| Chapter or system affected | |

## Checklist

- [ ] I read `CONTRIBUTING.md`; the file is in its canonical home (no duplicate, no `v2`).
- [ ] Every factual claim has a citation or a run ID; no new `⟦TBD⟧` outside an open task.
- [ ] If I used a source for the first time, it is in `sources/references.md` **and** `sources/verification-log.md` **and** `sources/evidence-map.md`.
- [ ] The tracker row is updated (`[~]`, `[?]` or `[x]`) and the evidence path is filled.
- [ ] `contributions/LOG.csv` has a row for this session (or the PR explains why not).
- [ ] A session handoff exists with the next action.
- [ ] `python scripts/sync.py verify` prints `PASS`.
- [ ] No secret, dataset, model, index or database volume is included.
- [ ] If two people touched the same area, the conflict was resolved with `sessions/CONFLICT-PLAYBOOK.md` and both contributions are credited.

## Notes for the reviewer

<!-- What should they check hardest? Which claim or number is least certain? -->

## Merge

Squash merge. No approval required; CI is the gate. Delete the branch after merge.
