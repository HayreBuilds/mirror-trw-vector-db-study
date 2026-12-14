#!/usr/bin/env python3
"""Safe synchronisation for a shared repository.

The problem this solves: two people edit the same area, one pushes first, the
second is rejected. The second person's commits are safe locally; this tool
fetches, backs up the branch, merges origin/main, and writes a conflict packet
with both sides instead of letting anyone force-push or discard work.

Commands
--------
  status    fetch, show ahead/behind, dirty files, and overlapping claims
  sync      backup the branch, fetch, merge origin/main; write a packet on conflict
  packet    write a conflict packet for the current merge/rebase
  verify    refuse unresolved conflicts, run the structural checks
  push      verify, then push the current branch; on rejection, print the recovery path
  doctor    local-only checks used by hooks (fast, no network)

Nothing here rewrites published history. No command uses --force.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SESSIONS = ROOT / "sessions"
CONFLICTS = SESSIONS / "conflicts"
TRACKER = ROOT / "plan/TRACKER.md"
PLAYBOOK = "sessions/CONFLICT-PLAYBOOK.md"
MAIN = "origin/main"


def git(*args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True, check=check)


def out(*args: str) -> str:
    return git(*args).stdout.strip()


def branch() -> str:
    name = out("rev-parse", "--abbrev-ref", "HEAD")
    if name and name != "HEAD":
        return name
    # Unborn branch: no commit yet, so git reports HEAD. Use the configured name.
    configured = out("symbolic-ref", "--short", "HEAD")
    return configured or "DETACHED"


def has_commits() -> bool:
    return git("rev-parse", "--verify", "HEAD").returncode == 0


def has_remote() -> bool:
    return "origin" in out("remote")


def fetch() -> None:
    if not has_remote():
        print("No origin remote; working locally.")
        return
    result = git("fetch", "--prune", "origin")
    if result.returncode != 0:
        print("warning: fetch failed; using the last known origin/main")
        print(result.stderr.strip()[:400])


def ahead_behind() -> tuple[int, int]:
    if not git("rev-parse", "--verify", MAIN).returncode == 0:
        return 0, 0
    text = out("rev-list", "--left-right", "--count", f"{MAIN}...HEAD")
    if not text:
        return 0, 0
    left, right = text.split()
    return int(right), int(left)  # ahead, behind


def dirty_files() -> list[str]:
    return [line for line in out("status", "--porcelain").splitlines() if line.strip()]


def merge_base() -> str:
    return out("merge-base", MAIN, "HEAD") or ""


def changed_files() -> list[str]:
    base = merge_base()
    files: set[str] = set()
    if base:
        files |= set(out("diff", "--name-only", f"{base}..HEAD").splitlines())
    files |= set(out("diff", "--name-only").splitlines())
    files |= set(out("diff", "--cached", "--name-only").splitlines())
    return sorted(f for f in files if f)


def parse_front_matter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    data = {}
    for line in text[3:end].strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return data


def open_claims() -> list[dict[str, str]]:
    claims = []
    for path in sorted(SESSIONS.glob("*/*.md")):
        if path.parent.name == "conflicts":
            continue  # conflict packets are not claims
        front = parse_front_matter(path)
        if front.get("status") not in {"open", "blocked"}:
            continue
        claims.append(
            {
                "person": front.get("person", "?"),
                "task": front.get("task", "?"),
                "updated": front.get("updated", "?"),
                "files": front.get("files", ""),
                "path": path.relative_to(ROOT).as_posix(),
            }
        )
    return claims


def tracker_rows() -> list[dict[str, str]]:
    rows = []
    for line in TRACKER.read_text(encoding="utf-8").splitlines():
        if re.match(r"^\| T-\d{3} \|", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 8:
                rows.append({"id": cells[0], "task": cells[2], "owner": cells[3],
                             "worker": cells[4], "status": cells[5]})
    return rows


def status(_: argparse.Namespace) -> int:
    if not has_remote():
        print("No origin remote configured.")
    else:
        fetch()
    b = branch()
    ahead, behind = ahead_behind()
    print(f"Branch:  {b}")
    print(f"Origin:  {MAIN}  ({'ahead ' + str(ahead) if ahead else 'not ahead'}, "
          f"{'behind ' + str(behind) if behind else 'not behind'})")
    dirty = dirty_files()
    print(f"Working tree: {'DIRTY — commit or stash before sync' if dirty else 'clean'}")
    for line in dirty[:20]:
        print(f"  {line}")

    files = changed_files()
    print(f"\nFiles touched by this branch ({len(files)}):")
    for item in files[:30]:
        print(f"  {item}")

    claims = open_claims()
    if claims:
        print("\nOpen claims:")
        for claim in claims:
            print(f"  {claim['person']} {claim['task']} updated {claim['updated']} files={claim['files'] or '—'}")
    tasks: dict[str, list[str]] = {}
    for claim in claims:
        tasks.setdefault(claim["task"], []).append(claim["person"])
    duplicates = {task: people for task, people in tasks.items() if len(people) > 1}
    if duplicates:
        print("\nWARNING — more than one open worker on the same task:")
        for task, people in duplicates.items():
            print(f"  {task}: {', '.join(people)} — read their logs before editing, or split by section")

    overlap = []
    changed = set(files)
    for claim in claims:
        declared = {item.strip() for item in claim["files"].split(",") if item.strip()}
        hit = sorted(changed & declared)
        if hit:
            overlap.append((claim, hit))
    if overlap:
        print("\nWARNING — your changed files overlap another open claim:")
        for claim, hit in overlap:
            print(f"  {claim['person']} {claim['task']}: {', '.join(hit[:8])}")
        print("  Read their session log and coordinate before resolving. See " + PLAYBOOK)

    if behind:
        print(f"\nAction: {behind} commit(s) behind {MAIN}. Run `python scripts/sync.py sync`.")
    elif dirty:
        print("\nAction: commit or stash, then run `python scripts/sync.py sync`.")
    else:
        print("\nAction: none. Push with `python scripts/sync.py push`.")
    return 0


def write_packet(conflicted: list[str], note: str = "") -> Path:
    CONFLICTS.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d-%H%M")
    safe_branch = re.sub(r"[^A-Za-z0-9._-]+", "-", branch())
    path = CONFLICTS / f"{stamp}-{safe_branch}.md"
    backups = [line.strip().lstrip("* ").strip() for line in out("branch", "--list", "backup/*").splitlines()]
    backup_label = backups[-1] if backups else "none found — create one with `git branch backup/<branch>-<time>`"
    lines = [
        "---",
        "type: conflict-packet",
        f"branch: {branch()}",
        f"created: {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}",
        "status: open",
        "---",
        "",
        f"# Conflict packet — {branch()}",
        "",
        f"**Backup branch:** `{backup_label}`",
        "",
        "> Do not force-push. Do not use `git checkout --ours` or `--theirs` for a whole file.",
        "> Both sides contain work. Read both, keep the supported content, record the decision.",
        "> Full procedure: `" + PLAYBOOK + "`.",
        "",
        "## State",
        "",
        "```",
    ]
    lines += out("status", "--short", "--branch").splitlines()
    lines += ["```", ""]
    if note:
        lines += [f"**Note:** {note}", ""]
    lines += ["## Conflicted files", ""]
    for item in conflicted:
        lines += [
            f"### `{item}`",
            "",
            "```bash",
            f"git diff -- {item}                 # combined diff",
            f"git show :2:{item} > /tmp/ours-{item.replace('/', '-')}",
            f"git show :3:{item} > /tmp/theirs-{item.replace('/', '-')}",
            f"# edit {item}, then: git add {item}",
            "```",
            "",
        ]
    lines += [
        "## Decision record (fill this in)",
        "",
        "| File | Kind (additive / competing / duplicate / contradiction) | Kept | Reason |",
        "|---|---|---|---|",
    ]
    for item in conflicted:
        lines.append(f"| `{item}` | | | |")
    lines += [
        "",
        "## After resolving",
        "",
        "```bash",
        "python scripts/sync.py verify",
        "git add <files> && git commit",
        "python scripts/sync.py push",
        "```",
        "",
        "Record a `C-xxx` row in `DECISIONS.md` if the conflict changed a decision, a number or a claim.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def sync(_: argparse.Namespace) -> int:
    if branch() == "main":
        print("You are on main. Work on a branch: git switch -c h/t-011-topic")
        return 1
    if not has_remote():
        print("No origin remote; nothing to sync.")
        return 0
    if dirty_files():
        print("Working tree is dirty. Commit or stash first; sync will not hide your work.")
        for line in dirty_files()[:20]:
            print(f"  {line}")
        return 1

    fetch()
    ahead, behind = ahead_behind()
    print(f"Branch {branch()}: ahead {ahead}, behind {behind}.")
    if behind == 0:
        print("Already up to date with origin/main. Push with `python scripts/sync.py push`.")
        return 0

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    backup = f"backup/{re.sub(r'[^A-Za-z0-9._/-]+', '-', branch())}-{stamp}"
    if git("branch", backup).returncode != 0:
        print(f"error: could not create backup branch {backup}")
        return 1
    print(f"Backup created: {backup} (your commits are safe there)")

    result = git("merge", "--no-edit", MAIN)
    print(result.stdout.strip())
    if result.returncode != 0:
        conflicted = [line for line in out("diff", "--name-only", "--diff-filter=U").splitlines() if line]
        path = write_packet(conflicted, "merge stopped; resolve the files listed above")
        print(f"\nMERGE STOPPED. Conflict packet: {path.relative_to(ROOT)}")
        print("Read the packet and the playbook. Do not force-push.")
        print("Both sides' commits are intact; the merge can be completed or aborted with `git merge --abort`.")
        return 1

    print("\nMerge completed without conflicts. Running checks …")
    verify(argparse.Namespace())
    print("Now push: python scripts/sync.py push")
    return 0


def packet(_: argparse.Namespace) -> int:
    conflicted = [line for line in out("diff", "--name-only", "--diff-filter=U").splitlines() if line]
    if not conflicted:
        print("No unresolved conflicts in the index.")
        return 0
    path = write_packet(conflicted)
    print(f"Packet written: {path.relative_to(ROOT)}")
    return 0


def conflict_markers() -> list[str]:
    result = git("grep", "-n", "-E", r"^(<<<<<<<|=======|>>>>>>>)", "--",
                 "*.py", "*.sh", "*.yml", "*.yaml", "*.json", "*.csv", "*.md")
    lines = []
    for line in result.stdout.splitlines():
        if PLAYBOOK in line or "/conflicts/" in line:
            continue
        if re.search(r":(<<<<<<<|=======|>>>>>>>)", line):
            lines.append(line)
    return lines


def verify(_: argparse.Namespace) -> int:
    problems: list[str] = []
    unmerged = [line for line in out("diff", "--name-only", "--diff-filter=U").splitlines() if line]
    if unmerged:
        problems.append(f"unresolved conflicts: {', '.join(unmerged)}")
    markers = conflict_markers()
    if markers:
        problems.append("conflict markers remain:\n    " + "\n    ".join(markers[:20]))
    if problems:
        print("FAIL — do not commit or push yet")
        for problem in problems:
            print(f"  - {problem}")
        print("Use `python scripts/sync.py packet` and " + PLAYBOOK)
        return 1
    for command in (
        [sys.executable, "scripts/scan_secrets.py"],
        [sys.executable, "scripts/check_repo.py"],
    ):
        result = subprocess.run(command, cwd=ROOT, text=True)
        if result.returncode != 0:
            print(f"FAIL — {command[-1]} did not pass")
            return 1
    print("PASS — no conflicts, no secrets, structure clean")
    return 0


def push(_: argparse.Namespace) -> int:
    if branch() == "main":
        print("Direct push to main is blocked by policy. Use a branch and a pull request.")
        return 1
    if verify(argparse.Namespace()) != 0:
        return 1
    ahead, behind = ahead_behind()
    if behind:
        print(f"Origin moved: you are {behind} commit(s) behind. Run `python scripts/sync.py sync` first.")
        return 1
    result = git("push", "-u", "origin", "HEAD")
    if result.returncode != 0:
        print("PUSH REJECTED — this is normal in a shared repository. Your commits are safe locally.")
        print(result.stderr.strip()[:800])
        print("\nRecovery:")
        print("  python scripts/sync.py status")
        print("  python scripts/sync.py sync     # merges origin/main, writes a conflict packet if needed")
        print("  # resolve, then:")
        print("  python scripts/sync.py verify")
        print("  python scripts/sync.py push")
        print("\nNever use --force. Read " + PLAYBOOK)
        return 1
    print(result.stdout.strip())
    print(result.stderr.strip())
    return 0


def doctor(_: argparse.Namespace) -> int:
    """Fast local checks for hooks: no network, no full repo scan."""
    problems = []
    unmerged = [line for line in out("diff", "--name-only", "--diff-filter=U").splitlines() if line]
    if unmerged:
        problems.append(f"unresolved conflicts: {', '.join(unmerged)}")
    markers = conflict_markers()
    if markers:
        problems.append("conflict markers remain: " + ", ".join(m.split(":", 1)[0] for m in markers[:8]))
    staged = [line for line in out("diff", "--cached", "--name-only").splitlines() if line]
    if branch() == "main" and staged:
        problems.append("you are on main with staged changes; create a branch before committing")
    if problems:
        print("doctor: FAIL")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print("doctor: PASS")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Safe sync and conflict handling.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func in [
        ("status", status),
        ("sync", sync),
        ("packet", packet),
        ("verify", verify),
        ("push", push),
        ("doctor", doctor),
    ]:
        command = sub.add_parser(name)
        command.set_defaults(func=func)
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
