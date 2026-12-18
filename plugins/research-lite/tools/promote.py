"""Promote an artifact to the shared canonical store, and track whether a second
independent build has confirmed it.

`<data root>/global/` is the single source of truth for core data: the files
every author reads. This is the only way in.

    python tools/promote.py <your built file> --note "why this is trusted"
    python tools/promote.py <your built file> --note "..." \\
        --confirmed-by "Jane's build in workspaces/jane-doe/panel2: N equal, means to 4 digits"
    python tools/promote.py --confirm panel.parquet --by "who, what code, what matched"
    python tools/promote.py --unconfirmed            # canonical files with one build only
    python tools/promote.py --unconfirmed --hook     # same, phrased for a SessionStart hook

Promoting copies the file to global/, makes it READ-ONLY, and appends a row to
project/global/data_manifest.md recording the hash, the shape, who promoted it,
when, from where, why it is trusted, and whether a second build confirmed it.

UNCONFIRMED IS ALLOWED
----------------------
A file one build produced can be promoted. The manifest records it as
unconfirmed, and Claude reminds people of that when the file is used. A second,
independent build — different code, from the raw sources — is the check that
turns it into confirmed, recorded with `--confirmed-by` at promotion or
`--confirm` later. Nothing here blocks on it.

Confirmation belongs to the bytes, not the name: if the file is rebuilt and
promoted again, the new version starts unconfirmed.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = next(p for p in Path(__file__).resolve().parents if (p / "CLAUDE.md").exists())
sys.path.insert(0, str(REPO))
from tools.runid import user_slug  # noqa: E402

# Set by the research-lite skill to <PROJECT>_DATA.
DATA_ENV = "@@DATA_ENV@@"

MANIFEST = REPO / "project" / "global" / "data_manifest.md"
HEADER = """# Canonical data manifest

Everything in `<data root>/global/` — the shared data every author reads.
Written by `tools/promote.py`; do not edit by hand. Append-only: a later row
about the same file supersedes an earlier one.

`second build` says whether an independent build has reproduced the file.
`none` means one build only: usable, and Claude will say so when it is used.

| file | date | by | event | rows x cols | sha256 (12) | second build | note |
|---|---|---|---|---|---|---|---|
"""


def describe(path: Path) -> str:
    try:
        import pandas as pd
        df = None
        if path.suffix == ".parquet":
            df = pd.read_parquet(path)
        elif path.suffix in (".pkl", ".pickle"):
            obj = pd.read_pickle(path)
            df = obj if hasattr(obj, "shape") and len(getattr(obj, "shape", ())) == 2 else None
        elif path.suffix == ".csv":
            df = pd.read_csv(path)
        if df is not None:
            return f"{len(df):,} x {df.shape[1]}"
    except Exception:
        pass
    return f"{path.stat().st_size // 1024:,} KB"


def _cell(s: str) -> str:
    return s.replace("|", "/").replace("\n", " ").strip()


def _append(row: list[str]) -> None:
    if not MANIFEST.exists():
        MANIFEST.parent.mkdir(parents=True, exist_ok=True)
        MANIFEST.write_text(HEADER, encoding="utf-8")
    with MANIFEST.open("a", encoding="utf-8") as fh:
        fh.write("| " + " | ".join(_cell(c) for c in row) + " |\n")


def status() -> dict[str, dict]:
    """Latest known state of each canonical file, read back from the manifest."""
    out: dict[str, dict] = {}
    if not MANIFEST.exists():
        return out
    for line in MANIFEST.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or cells[0] in ("file", "") or set(cells[0]) <= set("-"):
            continue
        name = cells[0].strip("`")
        event, sha, second = cells[3], cells[5].strip("`"), cells[6]
        if event == "promoted":
            out[name] = {"sha": sha, "confirmed": second not in ("none", ""),
                         "date": cells[1], "by": cells[2]}
        elif event == "confirmed" and name in out and out[name]["sha"] == sha:
            out[name]["confirmed"] = True
    return out


def unconfirmed() -> list[tuple[str, dict]]:
    return sorted((n, s) for n, s in status().items() if not s["confirmed"])


def head() -> str:
    return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                          capture_output=True, text=True).stdout.strip() or "no-commit"


def do_unconfirmed(hook: bool) -> int:
    u = unconfirmed()
    if hook:
        if u:
            names = ", ".join(n for n, _ in u)
            print(f"Unconfirmed canonical data (one build, no independent second build): "
                  f"{names}. When today's work uses these, remind the author once, as "
                  f"CLAUDE.md describes; do not insist on a second build.")
        return 0
    if not u:
        print("every canonical file is confirmed by a second build"
              if status() else "no canonical files yet")
        return 0
    print(f"{len(u)} canonical file(s) rest on one build:\n")
    for n, s in u:
        print(f"  {n:<36} promoted {s['date']} by {s['by']}  sha {s['sha']}")
    print("\nRecord a matching independent build with:\n"
          "  python3 tools/promote.py --confirm <file> --by \"who, what code, what matched\"")
    return 0


def do_confirm(name: str, by: str) -> int:
    st = status().get(name)
    if not st:
        print(f"{name} is not in the manifest — promote it first", file=sys.stderr)
        return 2
    data_root = os.environ.get(DATA_ENV)
    if data_root:
        f = Path(data_root).parent / "global" / name
        if f.exists():
            digest = hashlib.sha256(f.read_bytes()).hexdigest()[:12]
            if digest != st["sha"]:
                print(f"global/{name} no longer matches the manifest (sha {digest} vs "
                      f"{st['sha']}). Promote the current file first.", file=sys.stderr)
                return 1
    _append([f"`{name}`", f"{datetime.now(timezone.utc):%Y-%m-%d}", user_slug(),
             "confirmed", "", f"`{st['sha']}`", by, f"repo @{head()}"])
    print(f"recorded: {name} confirmed by a second build")
    return 0


def do_promote(path: str, note: str, confirmed_by: str | None, force: bool) -> int:
    src = Path(path).expanduser().resolve()
    if not src.is_file():
        print(f"no such file: {src}", file=sys.stderr)
        return 2

    data_root = os.environ.get(DATA_ENV)
    if not data_root:
        print(f"{DATA_ENV} is not set — see CLAUDE.md", file=sys.stderr)
        return 2
    glob_dir = Path(data_root).parent / "global"
    glob_dir.mkdir(parents=True, exist_ok=True)
    dst = glob_dir / src.name

    if dst.exists() and not force:
        print(f"{dst.name} is already canonical. Replacing it needs --force; the new "
              f"version starts unconfirmed unless you pass --confirmed-by.", file=sys.stderr)
        return 1

    digest = hashlib.sha256(src.read_bytes()).hexdigest()
    shape = describe(src)

    if dst.exists():
        dst.chmod(0o644)
    shutil.copy2(src, dst)
    dst.chmod(0o444)                       # read-only: nobody edits canon in place

    try:
        rel = str(src.relative_to(Path(data_root)))
    except ValueError:
        rel = str(src)

    _append([f"`{dst.name}`", f"{datetime.now(timezone.utc):%Y-%m-%d}", user_slug(),
             "promoted", shape, f"`{digest[:12]}`", confirmed_by or "none",
             f"{note} (from `{rel}`, repo @{head()})"])

    print(f"promoted {dst.name} -> {glob_dir}")
    print(f"  {shape}   sha256 {digest[:12]}   read-only")
    print(f"  recorded in {MANIFEST.relative_to(REPO)}")
    if not confirmed_by:
        print("  second build: none — recorded as unconfirmed")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", help="the file to promote")
    ap.add_argument("--note", help="why this is trusted, in one line")
    ap.add_argument("--confirmed-by", help="the independent build that reproduced it")
    ap.add_argument("--force", action="store_true", help="replace an existing canonical file")
    ap.add_argument("--confirm", metavar="FILE", help="record a second build for a canonical file")
    ap.add_argument("--by", help="with --confirm: who, what code, what matched")
    ap.add_argument("--unconfirmed", action="store_true",
                    help="list canonical files no second build has confirmed")
    ap.add_argument("--hook", action="store_true",
                    help="with --unconfirmed: one line for session context, silent if none")
    args = ap.parse_args()

    if args.unconfirmed:
        try:
            return do_unconfirmed(args.hook)
        except Exception:
            return 0 if args.hook else 1     # a hook must never break the session
    if args.confirm:
        if not args.by:
            ap.error("--confirm needs --by")
        return do_confirm(args.confirm, args.by)
    if not args.path or not args.note:
        ap.error("give a file and --note, or use --confirm / --unconfirmed")
    return do_promote(args.path, args.note, args.confirmed_by, args.force)


if __name__ == "__main__":
    raise SystemExit(main())
