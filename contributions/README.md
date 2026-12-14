# contributions/ — the append-only work ledger

`LOG.csv` is the raw evidence for Appendix E. One row per completed session, appended by
`python scripts/session.py handoff`. Do not edit a past row; append a correction row if needed.

## Columns

| Column | Meaning | Example |
|---|---|---|
| `date` | UTC date of the handoff | `2026-12-14` |
| `person` | `H`, `Y`, `B` or `N` | `H` |
| `task` | tracker ID | `T-011` |
| `area` | `plan`, `docs`, `sources`, `data`, `bench`, `results`, `scripts`, `rules`, `fix`, `misc` | `docs` |
| `minutes` | measured or honest estimate; `untimed` if not measured | `95` |
| `summary` | what was actually produced, one line | `Drafted §2.1–§2.2; verified [1]–[3]` |
| `evidence` | commit, path, run ID or URL | `commit abc1234` |
| `verified_by` | person who checked it, if any | `Y` |

## Rules

1. **Append only.** A row is a historical record, not a status field.
2. **One row per session**, not per file. The session log has the detail.
3. **Evidence or it did not happen.** A row with no evidence is not counted in Appendix E.
4. **Credit takeovers.** The original worker keeps their rows; the new worker adds their own. The
   appendix names both.
5. **Review credit.** A reviewer adds a row with `area = review` (use `misc` if the enum is fixed) or
   notes the review in the summary; the appendix can then show it.
6. **No inflation.** An estimate is labelled as an estimate; `untimed` is acceptable.
7. **No personal data.** Names and GitHub handles only; no student IDs, no contact details.

## From ledger to appendix

At the end (T-044), Yohannes groups rows by person and area, sums the timed minutes, lists the
artefacts and the reviews, and writes Appendix E. The table must match the CSV; if it does not, the
CSV is right.

## Correction rows

If a row is wrong, append a new row with the same task and a summary beginning `CORRECTION:`. Do not
rewrite history; the reviewer can see both.

## Bootstrap

The first row records the repository foundation. It is deliberately `untimed`: no one measured the
setup, and inventing a number would violate the evidence rule.
