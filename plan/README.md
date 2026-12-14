# The plan — a seven-day sprint

**Day 1** Monday 14 December 2026 → **Day 7** Sunday 20 December 2026.
Submission target: **Sunday 20 December 2026, 23:59** (confirm the exact time — Q-001).

The three-week plan supplied at the start is preserved unchanged in
[`sources/original-brief/`](../sources/original-brief/); it is not the schedule. This sprint is the
plan of record (D-001). The report structure is the supplied 61-component list (D-002).

## Files

| File | What it is |
|---|---|
| [`TRACKER.md`](TRACKER.md) | every task, owner, worker, day, status and evidence — the only progress view |
| [`sprint/D1.md`](sprint/D1.md) … [`D7.md`](sprint/D7.md) | the detail for each day: goal, gate, tasks, risks |
| [`../sessions/HANDOFF.md`](../sessions/HANDOFF.md) | generated board: where each person stopped |
| [`../contributions/LOG.csv`](../contributions/LOG.csv) | append-only record of work and evidence |

If the tracker and a day file disagree, the **day file is right**; fix the tracker the same day.

## The shape of the week

| Day | Date | Theme | Gate (must be true at end of day) |
|---|---|---|---|
| **D1** | Mon 14 Dec | Foundation, scope, sources | repository live; scope and RQs frozen; rubric confirmed; 20+ sources logged |
| **D2** | Tue 15 Dec | Environment, harness, first drafts | three systems reachable; SIFT1M downloaded and checksummed; Chapters 2–3 drafted |
| **D3** | Wed 16 Dec | Adapters, pilot | pilot run on three systems; exact ground truth verified; MongoDB go/no-go |
| **D4** | Thu 17 Dec | Pilot analysis, scope freeze | parameter grid locked; no new system after today; Chapters 4–5 drafted |
| **D5** | Fri 18 Dec | Core runs | SIFT1M core runs complete; MS MARCO go/no-go; raw results committed |
| **D6** | Sat 19 Dec | Analysis, writing, integration | Chapters 6–8 drafted; figures generated; full draft assembled |
| **D7** | Sun 20 Dec | Review, QA, submit | all 59 required components; references resolve; PDF submitted |

## Rules of the sprint

1. **No waiting.** Ownership is accountability; any member may claim, help or take over (D-003).
   Help is always allowed. Takeover needs a recorded reason and a session entry.
2. **Scope freezes on Day 4.** After that: no new system, no new dataset, no new research question.
   Cut stretch items, not the report.
3. **Evidence before prose.** A paragraph that needs a number waits for the run; write the
   surrounding argument and leave `⟦TBD⟧` with a task ID.
4. **Small commits, pushed often.** Unpushed work is invisible and cannot be resumed.
5. **The critical path is:** environment → data → ground truth → pilot → core runs → analysis →
   full draft → submit. Protect it. Writing happens in parallel, not after.
6. **Stop experiments on Day 6, 12:00.** Whatever is not measured by then is reported as not
   measured, with the reason. Do not let a missing run consume the submission.

## Daily rhythm

- **Morning (15 min, async is fine):** each person posts done / next / blocked in their session
  log or the pull request. Update `STATUS.md` only if the state changed.
- **During the day:** work on a branch, commit, push.
- **Evening:** `session.py handoff`, tracker row, ledger row, one pull request. Merge when CI is
  green. You do not need an approval.

## What gets cut first

In order: Milvus/Redis measurement → MS MARCO semantic benchmark (keep as a qualitative example) →
concurrency 32 → extra index settings → optional GloVe/GIST. **Never cut:** exact ground truth,
three repetitions, the reference check, the limitations section, or the contribution ledger.
