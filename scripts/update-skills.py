"""Refresh VOLTE's selected skills, or verify them against their recorded commits."""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = Path("skill-sources.json")
SKILLS = Path(".agents/skills")

# These two website skills publish their metadata separately in Varlock's
# /.well-known/agent-skills/index.json. Orca needs it inside SKILL.md.
DESCRIPTIONS = {
    "varlock-docs-search": "Search and reference varlock documentation via the hosted Docs MCP endpoint or llms.txt.",
    "varlock-agent-readiness": "Discover and verify the machine-readable discovery endpoints published by varlock.dev.",
}


def skill_file(name, data):
    if name in DESCRIPTIONS and not data.startswith(b"---"):
        header = f"---\nname: {name}\ndescription: {DESCRIPTIONS[name]}\n---\n"
        data = header.encode() + data
    text = data.decode().replace("\r\n", "\n")
    header, end, _ = text[4:].partition("\n---\n")
    if (not text.startswith("---\n") or not end or len(data) > 256 * 1024
            or f"name: {name}" not in header.splitlines()
            or not re.search(r"^description:[ \t]+\S", header, re.M)):
        raise ValueError(f"Review missing or changed skill metadata for {name}")
    return data


def snapshot(vendor, source, ref):
    """Read Git objects without checking out or executing upstream code."""
    with tempfile.TemporaryDirectory() as tmp:
        def git(*args):
            return subprocess.check_output(["git", "-C", tmp, *args])

        git("init", "-q", "--bare")
        git("remote", "add", "origin", f"https://github.com/{source['repo']}.git")
        git("config", "remote.origin.promisor", "true")
        git("config", "remote.origin.partialclonefilter", "blob:none")
        git("fetch", "-q", "--no-tags", "--depth=1", "--filter=blob:none", "origin", ref)
        commit = git("rev-parse", "FETCH_HEAD").decode().strip()

        if not git("ls-tree", commit, "--", "LICENSE").startswith(b"100644 blob "):
            raise ValueError(f"Review the license for {vendor}")
        files = {Path(f"licenses/{vendor}.txt"): git("cat-file", "blob", f"{commit}:LICENSE")}
        for prefix in source["paths"]:
            name = Path(prefix).name
            folder = SKILLS / name
            entries = git("ls-tree", "-rz", commit, "--", prefix + "/")
            for entry in entries.split(b"\0")[:-1]:
                info, path = entry.decode().split("\t", 1)
                mode, kind, sha = info.split()
                relative = Path(path).relative_to(prefix)
                if (mode != "100644" or kind != "blob" or relative.suffix != ".md"
                        or not re.fullmatch(r"[A-Za-z0-9._/-]+", str(relative.as_posix()))
                        or any(p.startswith(".") for p in relative.parts)
                        or (relative.name == "SKILL.md" and len(relative.parts) != 1)):
                    raise ValueError(f"Review unexpected file or mode at {path}")
                files[folder / relative] = git("cat-file", "blob", sha)
            skill = folder / "SKILL.md"
            if skill not in files:
                raise ValueError(f"Missing {source['repo']}/{prefix}/SKILL.md")
            files[skill] = skill_file(name, files[skill])
        return commit, files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify recorded commits without writing")
    args = parser.parse_args()
    os.chdir(ROOT)
    sources = json.loads(SOURCES.read_text())
    folders = [SKILLS / Path(p).name for src in sources.values() for p in src["paths"]]
    if len(set(folders)) != len(folders):
        raise ValueError("Duplicate skill directory in skill-sources.json")
    for path in [SOURCES, SKILLS.parent, SKILLS, Path("licenses"), *folders]:
        if path.is_symlink() or (path.is_dir() and path not in (SKILLS.parent, SKILLS)
                                and any(f.is_symlink() for f in path.rglob("*"))):
            raise SystemExit(f"Unexpected local symlink in {path}")
    if not args.check and subprocess.check_output(
        ["git", "status", "--porcelain", "--ignored", "--untracked-files=all",
         "--", SOURCES, "licenses", *folders]
    ):
        raise SystemExit("Commit or stash local changes to the managed files first.")

    updates, removals = {}, set()
    for vendor, source in sources.items():
        ref = source["commit"] if args.check else "refs/heads/" + source["branch"]
        commit, files = snapshot(vendor, source, ref)
        existing = {f for p in source["paths"] for f in (SKILLS / Path(p).name).rglob("*")
                    if f.is_file() or f.is_symlink()}
        stale = existing - files.keys()
        changed = {p: data for p, data in files.items()
                   if not p.is_file() or p.read_bytes() != data}
        if stale or changed:
            print(f"{vendor}: {len(changed)} added or changed, {len(stale)} removed")
            source["commit"] = commit
            updates.update(changed)
            removals.update(stale)

    if not updates and not removals:
        print("All tracked skill files and licenses match.")
        return
    if args.check:
        raise SystemExit("Vendored files differ from the recorded sources.")
    for path in removals:
        path.unlink()
    for path, data in updates.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    SOURCES.write_text(json.dumps(sources, indent=2) + "\n")


if __name__ == "__main__":
    main()
