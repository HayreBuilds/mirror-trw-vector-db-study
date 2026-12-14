# sessions/ — where each person stopped

This folder is the memory of the project. It is committed so that anyone can resume anyone's work on
any machine without that person's laptop, chat history or local notes.

## Layout

```
sessions/
  README.md            this file
  TEMPLATE.md          the shape of one session log
  HANDOFF.md           generated board — do not edit by hand
  H/                   Hayredin
  Y/                   Yohannes
  B/                   Bemnet
  N/                   Nahom
```

One file per person per session: `YYYY-MM-DD-HHMM-<task>.md`. The file name is written by
`scripts/session.py`; do not rename a log after the fact.

## The loop

```bash
# 1. Start and declare the files you expect to touch
python scripts/session.py start --person H --task T-011 --goal "Draft §2.1 and §2.2" \
  --files "docs/report/02-background.md,sources/references.md"

# 2. Work, commit, push

# 3. Note a decision or a dead end (optional but useful)
python scripts/session.py note --person H --text "SIFT loader works; metric must stay L2"

# 4. If blocked
python scripts/session.py block --person H --reason "MongoDB image has no search" --who "H, by D3"

# 5. End with a handoff
python scripts/session.py handoff --person H \
  --done "§2.1–§2.2 drafted; [1]–[3] verified" \
  --next "Draft §2.3; check cosine vs L2 wording" \
  --files "docs/report/02-background.md,sources/references.md" \
  --evidence "commit abc1234" \
  --minutes 95
```

`handoff` does four things: closes the log, regenerates `HANDOFF.md`, appends a row to
`contributions/LOG.csv`, and prints what to commit.

## Reading someone else's trail

```bash
python scripts/session.py resume B
```

This prints the board, every person's latest next action, and the free tasks. To go deeper, open the
latest file in `sessions/<X>/`; it lists what was done, what was not, the exact next step, the files,
the evidence and the blockers.

## Front matter

```yaml
---
person: H
name: Hayredin
task: T-011
goal: Draft §2.1 and §2.2
started: 2026-12-14T15:30:00Z
updated: 2026-12-14T17:05:00Z
status: open        # open | blocked | closed
branch: docs/chapter-2
---
```

Do not change `person`, `started` or the file name. `status` and `updated` are maintained by the
tool. A closed log is never reopened; start a new session for new work.

## Rules

1. **A session that ends without a handoff is invisible.** Write it before you stop.
2. **One file per person per session.** Two people never edit the same log, so there is no conflict.
3. **Record what is not done.** The next person needs the gap more than the achievement.
4. **Name the next action exactly**: a command, a file, a paragraph, a source to verify. "Continue"
   is not a next action.
5. **Evidence is a path, a commit, a run ID or a URL.** Not "I worked on it".
6. **A takeover is recorded, not hidden.** Use `takeover`; keep the previous person's credit.
7. **No secrets, no personal data, no pasted chat.** This folder is public to the group and may be
   made public later.

## Two people, one file

The session log records **which files you expect to touch** (`files:` in the front matter). The
generated board lists every open claim and flags two workers on the same task. `sync.py status`
compares your changed files with every open claim and warns before you push.

If you are already overlapping:

1. Read the other person's latest log.
2. If the work is additive, split by section and note the split in both logs.
3. If you must both edit the same file, one person owns the integration and the other sends the
   content; record who does what.
4. On a rejected push, `python scripts/sync.py sync` merges; a conflict produces a packet in
   `sessions/conflicts/`.

Full decision rules: [`CONFLICT-PLAYBOOK.md`](CONFLICT-PLAYBOOK.md).

## Conflict policy

- Session logs: one file per person, so no conflict.
- `HANDOFF.md`: generated. Take either side and run `python scripts/session.py board`.
- `LOG.csv`: append-only, `merge=union`. Keep both rows; never delete a row to resolve a conflict.
- `plan/TRACKER.md`: the only shared table. If two edits conflict, keep both task rows and fix the
  status by hand in one commit.
- `sources/references.md`: numbers are global. If both sides added a number, renumber one side and
  update every citation in the same commit.
- `results/raw/`: immutable. Two runs cannot share an ID; the later one gets a new timestamp.

## For the AI agent

You may append to a person's open session with `note`, and you must write a handoff when you stop.
Do not rewrite history, do not delete a blocker, and do not invent evidence. If you take over, say so
in the log and keep the original owner in the tracker.
