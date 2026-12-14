# Conflict playbook — prevent, merge, keep the best of both

Two people can legitimately work on the same thing in a seven-day sprint. The failure mode is not the
overlap; it is a force-push that erases one side, or a silent overwrite that loses a verified number.
This playbook makes overlap visible, recoverable and useful.

**One sentence:** never force-push, never discard the other side, and keep the content with the better
evidence — or keep both when they describe different conditions.

---

## 1. Prevent it before it happens (the cheap path)

| Lever | What to do | Why it works |
|---|---|---|
| **Declare the claim** | `session.py start --files "docs/report/02-background.md,..."` | The board shows who is touching which file. |
| **Unique branch** | `h/t-011-background`, `b/t-030-qdrant` | Two people cannot collide on a branch name. |
| **Push early** | Commit and push the branch within 30 minutes, even if incomplete. Open a draft PR. | Unpushed work is invisible; a pushed branch can be seen and merged. |
| **Small commits** | One idea per commit; pull `main` daily. | Small merges are cheap; a 500-line divergence is not. |
| **Split by section** | Two people on one chapter take different headings, not the same paragraph. | Git merges non-overlapping hunks automatically. |
| **Help, do not duplicate** | If a task is `[~]` with a fresh session, add a note, review, or take a different task. | The tracker is advisory: help is welcome, silent duplication is not. |
| **Pre-push guard** | `scripts/hooks/pre-push` fetches and refuses a stale push. | You learn before the rejection, not after. |

Run before you start:

```bash
python scripts/sync.py status
```

It prints ahead/behind, dirty files, open claims, duplicate workers and **file overlaps**. If it warns,
read the other session log first. This is the single most useful habit in the repository.

---

## 2. The push was rejected. What now?

Your commits are safe locally. A rejected push means `origin/main` moved; it does **not** mean your
work is lost, and it is **not** a reason to force-push.

```bash
python scripts/sync.py status      # see what moved and who touched it
python scripts/sync.py sync        # backup branch + fetch + merge origin/main
```

`sync` creates `backup/<branch>-<timestamp>` before merging. If the merge is clean, it runs the
checks and tells you to push. If it conflicts, it stops and writes a **conflict packet** in
`sessions/conflicts/` with:

- the branch and the backup name;
- the conflicted files;
- commands to view *both* sides (`git show :2:file`, `git show :3:file`);
- a decision table to fill in.

**Do not** run `git checkout --ours .` or `git checkout --theirs .` for a whole file. That is a
silent deletion of one person's work. Resolve file by file, hunk by hunk.

If you are unsure, abort the merge and ask for a second pair of eyes:

```bash
git merge --abort     # your branch returns to its pre-merge state; backup still exists
```

---

## 3. How to decide what to keep (the "best of both" matrix)

Read both versions first. Classify the conflict, then apply the rule. The goal is not "mine wins"; it
is the strongest final artefact.

| Kind of conflict | What it looks like | Decision rule |
|---|---|---|
| **Additive** | Both added different paragraphs, rows, sources, tests | **Keep both.** Order them logically, remove only exact duplicates. Credit both. |
| **Complementary** | Same section, one side has the mechanism, the other the example | **Merge both.** One paragraph often becomes stronger. |
| **Duplicate** | Same source, same row, same citation | Keep one copy; check the number/DOI; credit both in the ledger if both verified it. |
| **Competing claim** | Same sentence, different source or wording | Keep the **higher evidence tier** (E1 > E2 > E3 > E4 > E5). If both are E1 and compatible, keep both with attribution. |
| **Contradictory number** | Two different measured values | Prefer the run with a valid run ID, the stated config, and more repetitions. If both are valid under different conditions, **report both as separate conditions**; never average them. |
| **Code** | Two implementations or two fixes | Keep the one that passes the checks and is simpler; port the missing tests/ideas from the other. Run both if they solve different cases. |
| **Config** | Different parameter values | Make two named configs, or keep the pre-registered one for the main run and the other as a labelled sensitivity run. |
| **Tracker / ledger / session** | Two rows for the same task or session | Keep **both rows**; fix status once. The ledger is append-only: credit both people. |
| **Plan / deadline** | Different dates or scope | One `DECISIONS.md` row (`C-xxx`), one resolution; Yohannes decides if the group cannot. |

**Tie-breaker order:** verified evidence → reproducibility (run ID, config) → recency of the source →
clarity for the reader → effort. Effort alone never wins; a correct short paragraph beats a long
unsupported one.

**If both sides are right in different ways, keep both and say so.** Example: pgvector was faster at
low concurrency, Qdrant at high concurrency. The result is a condition, not a contradiction.

---

## 4. The agent algorithm (use this exactly)

When you are the agent resolving a conflict:

1. **Stop.** Do not `push --force`, do not `reset --hard`, do not delete a branch.
2. **Read the packet and both session logs.** Identify the people, tasks and evidence.
3. **Classify** each conflicted file with the matrix above.
4. **Preserve.** For each hunk, choose the supported version or combine. Never remove a citation,
   run ID, row or test without a reason.
5. **Check the evidence.** If the two sides disagree on a number, open the raw run or the source. If
   neither can be verified, mark `⟦TBD⟧` and add a task; do not pick the prettier number.
6. **Test.** Run `python scripts/sync.py verify`; run the relevant harness/config if code changed.
7. **Record.** Fill the packet's decision table. Add a `C-xxx` row to `DECISIONS.md` if a decision,
   claim or number changed. Note the merge in the session log.
8. **Credit.** Keep both names in the ledger and Appendix E; the person who resolved adds a row.
9. **Push** with `python scripts/sync.py push`. Never force.

If the conflict is too large to resolve safely in the time left, keep both versions in separate
branches, choose the one that supports the report's claims, and record the other as future work. Do
not let a merge consume the submission.

---

## 5. Special files

| File | Rule |
|---|---|
| `sessions/<X>/*.md` | One file per person per session, so no conflict. Never edit another person's log. |
| `sessions/HANDOFF.md` | Generated. Take either side, then `python scripts/session.py board`. |
| `contributions/LOG.csv` | Append-only, `merge=union` configured. Keep both rows; never delete a row. |
| `plan/TRACKER.md` | Shared table. Keep both task rows; fix status once, by hand. |
| `sources/references.md` | Numbers are global. If both added `[32]`, renumber one side and update every citation in the same commit. |
| `sources/verification-log.md` | Append-only rows; if both added `V-032`, renumber one and keep both checks. |
| `results/raw/*` | Immutable. Two runs with the same ID cannot both exist; the later one gets a new timestamp/ID. Never merge or edit raw data. |
| `docs/report/*.md` | Resolve by section/paragraph, not wholesale. The chapter is the unit of quality. |
| `benchmark/*.py` | Keep the version that passes; port the other's tests. Run the smoke test. |

---

## 6. After the merge

```bash
python scripts/sync.py verify
git add <resolved files>
git commit                      # the merge commit message says what was kept and why
python scripts/sync.py push
```

Then:

- update the tracker row (owner, worker, status, evidence);
- append a ledger row with the merge as evidence;
- write a session handoff that names the conflict and the decision;
- if a claim changed, update `sources/evidence-map.md` and the report text in the same PR.

---

## 7. Postmortem (two minutes, not a meeting)

If the conflict cost more than 15 minutes, add one line to the next session log:

- what overlapped;
- why it was invisible (late push, undeclared file, same branch);
- what will prevent it next time (declare files, split section, push earlier).

The repository gets better only if the near-miss is written down. No blame: the goal is a finished,
honest report, not a clean-looking history.
