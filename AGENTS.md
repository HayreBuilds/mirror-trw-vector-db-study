# AGENTS — operating checklist

Read this before touching the repository, whether you are a new member, a returning member on a
different machine, or an AI agent. It is deliberately short. The rules are in
[`CONTRIBUTING.md`](CONTRIBUTING.md); this file is the order of operations.

## 1. First ten minutes

```bash
git clone https://github.com/Hayredin950/trw-vector-db-study.git
cd trw-vector-db-study
./scripts/bootstrap.sh "Your Name" "you@example.com"
python scripts/session.py resume H        # H, Y, B or N
```

Then read, in order: `README.md`, `CONTRIBUTING.md`, `GLOSSARY.md`, `STATUS.md`,
`plan/TRACKER.md`, `sessions/HANDOFF.md`, and today's `plan/sprint/D<n>.md`.

## 2. Before writing anything

- [ ] The topic does not already have a canonical file. Search first:
      `rg -l "the topic" .`
- [ ] The file path follows `CONTRIBUTING.md` §2. Append to the existing file if one exists.
- [ ] The claim I am about to write has a source in `sources/references.md` or a run in
      `results/raw/`. If not, write `⟦TBD⟧` and add a task.
- [ ] I am not adding a top-level entry, a `v2` file, a `final` file, or a second copy.

## 3. Claiming and finishing

```bash
python scripts/session.py start --person H --task T-011 --goal "Draft §2.1 and §2.2"
# edit; commit small; push the branch
python scripts/session.py handoff --person H \
  --done "§2.1–§2.2 drafted; [1]–[3] verified" \
  --next "Draft §2.3; confirm the cosine/L2 equivalence wording" \
  --files "docs/report/02-background.md,sources/references.md" \
  --evidence "commit <sha>"
```

A task is finished only when the deliverable exists, its claims are sourced, the tracker and
`contributions/LOG.csv` are updated in the same pull request, and `check_repo.py` prints `PASS`.

## 4. If you are taking over

You may help at any time. Take over when the worker asked, the task is blocked, the last session
is older than 6 hours with the deadline inside 48 hours, or the worker handed it over.

```bash
python scripts/session.py takeover --person B --task T-018 --from H --reason "No update for 8 h"
```

Keep the original owner in the tracker. Credit both people in the ledger and in Appendix E. Do not
delete unfinished work; fix it or mark it clearly.

## 5. Before every push

```bash
python scripts/sync.py status      # ahead/behind + overlapping claims
python scripts/sync.py sync        # only if behind; backup + merge, never force
python scripts/sync.py push        # verify + push, with a recovery path
```

- No secret, token, password, key, `.env`, dataset, model weight or database volume.
- No number that cannot be traced.
- No citation that was not opened.
- No direct push to `main`; open a pull request. CI must be green. You may merge your own PR.
- **Push rejected?** Your commits are safe. Never `--force`, never `reset --hard`, never delete the
  branch. Run `sync.py sync`; if it conflicts, read `sessions/CONFLICT-PLAYBOOK.md` and the packet it
  writes. Keep the best-supported content or both complementary versions; credit both people.

## 5b. If someone else is already on the task

`session.py start` checks the tracker and the latest session. If another person has a fresh session,
it stops you and offers help, takeover or another task. Do not bypass it with `--force` unless you
have agreed to share. Declare the files you expect to touch with `--files` so the board can show
overlaps.

## 6. If you are an AI agent

- Follow the same rules. You have no authority to invent evidence.
- Do not print, request or copy credentials. Do not run `env`/`printenv` or `cat` a credentials file.
- Do not rewrite another member's session log. Add your own.
- Do not change scope, systems, datasets or deadlines without a `DECISIONS.md` row.
- When a task is done, update the tracker, append to the ledger, write a handoff, run both checks,
  and report exactly what changed with file paths.

## 7. The five files that must never go stale

`STATUS.md`, `plan/TRACKER.md`, `sessions/HANDOFF.md`, `contributions/LOG.csv`, and
`sources/verification-log.md`. If you changed the project, one of them changed too.
