#!/usr/bin/env python3
"""Dry run: what each plugin repo's description, homepage and topics should become.

Read-only. Prints, per repo, the changes and the gh commands that would apply them.
Usage: python3 tools/repo_metadata.py [--owner ko-toolbox] [--src ../koreader-plugins]

Why: KOReader's plugin browsers (Plugin Manager's Discover, appstore.koplugin) and GitHub
search look for the `koreader-plugin` topic, which none of these repos carried on 2026-12-14.
"""

import argparse
import json
import subprocess
from pathlib import Path

SITE = "https://ko-toolbox.github.io"
BASE_TOPICS = ["koreader", "koreader-plugin", "kobo", "e-ink", "ereader"]
CATEGORY_TOPICS = {
    "logic": ["puzzle", "logic-puzzle", "game"],
    "sudoku": ["sudoku", "puzzle", "game"],
    "words": ["word-game", "game"],
    "board": ["board-game", "game"],
    "cards": ["card-game", "dice-game", "game"],
    "classic": ["puzzle", "game"],
    "party": ["party-game", "game"],
    "duo": ["two-player", "game"],
    "tools": ["utility"],
}
KEEP = {"koreader-plugins"}  # existing topic kept on purpose


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", default="ko-toolbox")
    ap.add_argument("--src", default=str(Path(__file__).resolve().parents[2] / "koreader-plugins"))
    args = ap.parse_args()

    manifest = json.loads((Path(args.src) / "manifest.json").read_text(encoding="utf-8"))
    raw = subprocess.run(
        ["gh", "repo", "list", args.owner, "--limit", "1000",
         "--json", "name,description,homepageUrl,repositoryTopics,isArchived"],
        check=True, capture_output=True, text=True).stdout
    repos = {r["name"]: r for r in json.loads(raw)}

    changed = missing = 0
    for p in sorted(manifest["plugins"], key=lambda x: x["dir"]):
        name = p["dir"]
        r = repos.get(name)
        if not r:
            missing += 1
            print(f"# MISSING {args.owner}/{name}")
            continue
        current = sorted(t["name"] for t in (r.get("repositoryTopics") or []))
        topics = sorted(set(BASE_TOPICS + CATEGORY_TOPICS.get(p.get("category", "tools"), []))
                        | (set(current) & KEEP))
        d = p["description"].strip()
        desc = f"{d if d[-1] in '.!?' else d + '.'} KOReader plugin."
        home = f"{SITE}/#{p['id']}"
        cmds = []
        if (r.get("description") or "") != desc or (r.get("homepageUrl") or "") != home:
            cmds.append(f"gh repo edit {args.owner}/{name} --description {json.dumps(desc, ensure_ascii=False)} "
                        f"--homepage {home}")
        add = [t for t in topics if t not in current]
        if add:
            cmds.append(f"gh repo edit {args.owner}/{name} " + " ".join(f"--add-topic {t}" for t in add))
        if cmds:
            changed += 1
            note = "  # archived: edits need unarchiving" if r.get("isArchived") else ""
            print(f"# {name}{note}")
            for c in cmds:
                print(c)
    print(f"# {changed} repo(s) to update, {missing} missing under {args.owner}")


if __name__ == "__main__":
    main()
