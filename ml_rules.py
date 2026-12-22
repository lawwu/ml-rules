#!/usr/bin/env python3
"""Check the rules and bundle them into the one file that tools read.

    ./ml_rules.py check            is everything consistent, and is ml-rules.json up to date?
    ./ml_rules.py build            write ml-rules.json
    ./ml_rules.py export FILE      build, then copy ml-rules.json into a tool
    ./ml_rules.py list             print every rule with its sources

Standard library only (Python 3.11+).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
BUNDLE = "ml-rules.json"
JUDGED_BY = {"measurement", "evidence", "person"}
FIELDS = {"id", "says", "sources", "only_for", "judged_by", "weight", "ask", "note"}


def load(root: Path = ROOT) -> dict[str, Any]:
    spec = tomllib.loads((root / "rules.toml").read_text(encoding="utf-8"))
    sources = {}
    for path in sorted((root / "sources").glob("*.toml")):
        source = tomllib.loads(path.read_text(encoding="utf-8"))
        sources[source.pop("id")] = source
    return {"name": "ml-rules", "version": spec["version"], "sources": sources,
            "rules": spec["rule"]}


def problems(spec: dict[str, Any]) -> list[str]:
    """Everything wrong with the spec, in words. Empty means it is fine."""
    out = []
    if not re.fullmatch(r"\d+\.\d+\.\d+", spec["version"]):
        out.append(f"version {spec['version']!r} is not like 1.2.3")
    for sid, source in spec["sources"].items():
        for item, body in source["items"].items():
            if body["section"] not in source["sections"]:
                out.append(f"{sid}#{item}: unknown section {body['section']!r}")
        out += [f"{sid}#{item}: skipped, but there is no such item"
                for item in source.get("skipped", {}) if item not in source["items"]]
    known = {f"{sid}#{item}" for sid, s in spec["sources"].items() for item in s["items"]}
    seen, cited = set(), set()
    for rule in spec["rules"]:
        rid = rule.get("id", "?")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", rid):
            out.append(f"{rid}: an id is lowercase words joined by hyphens")
        if rid in seen:
            out.append(f"{rid}: id used twice")
        seen.add(rid)
        if extra := set(rule) - FIELDS:
            out.append(f"{rid}: unknown field {', '.join(sorted(extra))}")
        if not rule.get("says"):
            out.append(f"{rid}: says nothing")
        if not rule.get("only_for", "x"):
            out.append(f"{rid}: only_for is empty; leave it out for a rule for every project")
        refs = rule.get("sources", [])
        out += [f"{rid}: no such source item {r}" for r in refs if r not in known]
        cited |= set(refs)
        if not refs and not rule.get("note"):
            out.append(f"{rid}: a rule of your own needs a note saying why")
        how = rule.get("judged_by")
        if how not in JUDGED_BY:
            out.append(f"{rid}: judged_by must be one of {', '.join(sorted(JUDGED_BY))}")
        if (how == "person") != ("ask" in rule):
            out.append(f"{rid}: ask is for rules a person judges, and only those")
        # A source with its own scoring decides what its tests are worth. We weigh the rest.
        ours = not refs or any("scoring" not in spec["sources"].get(r.split("#")[0], {})
                               for r in refs)
        if (how != "person" and ours) != ("weight" in rule):
            out.append(f"{rid}: weight is for rules a tool judges and no source scores")
        if not isinstance(rule.get("weight", 0), int) or rule.get("weight", 0) < 0:
            out.append(f"{rid}: weight must be a whole number, 0 or more")
    skipped = {f"{sid}#{item}" for sid, s in spec["sources"].items()
               for item in s.get("skipped", {})}
    out += [f"{r}: skipped, but a rule covers it" for r in sorted(skipped & cited)]
    out += [f"{r}: no rule covers it, and [skipped] doesn't say why"
            for r in sorted(known - cited - skipped)]
    return out


def bundle(spec: dict[str, Any]) -> str:
    """The JSON tools read. The digest shows if a copy was edited, or if two copies differ."""
    body = json.dumps(spec, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = "sha256:" + hashlib.sha256(body.encode()).hexdigest()
    return json.dumps({**spec, "digest": digest}, ensure_ascii=False, indent=1) + "\n"


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    ap = argparse.ArgumentParser(description="Check and bundle the rules.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "build", "list"):
        sub.add_parser(name)
    sub.add_parser("export").add_argument("file", type=Path)
    args = ap.parse_args(argv)

    spec = load(root)
    if found := problems(spec):
        print("\n".join(found), file=sys.stderr)
        return 1
    text, target = bundle(spec), root / BUNDLE
    if args.cmd == "list":
        for rule in spec["rules"]:
            weight = f"  weight {rule['weight']}" if "weight" in rule else ""
            only = f"  only for {rule['only_for']}" if "only_for" in rule else ""
            print(f"{rule['id']}  ({rule['judged_by']}{weight}){only}\n    {rule['says']}\n"
                  f"    {', '.join(rule['sources']) or 'our own'}")
        return 0
    if args.cmd == "check":
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            print(f"{BUNDLE} is out of date: run ./ml_rules.py build", file=sys.stderr)
            return 1
        print(f"ml-rules {spec['version']}: {len(spec['rules'])} rules from "
              f"{len(spec['sources'])} sources, all consistent")
        return 0
    if args.cmd == "export" and args.file.exists():
        old, new = json.loads(args.file.read_text(encoding="utf-8")), json.loads(text)
        if old["version"] == new["version"] and old["digest"] != new["digest"]:
            print(f"{args.file} already has a different {new['version']}. Raise the version in "
                  "rules.toml, so a changed score can be traced to changed rules.",
                  file=sys.stderr)
            return 1
    target.write_text(text, encoding="utf-8")
    print(f"wrote {target}")
    if args.cmd == "export":
        args.file.write_text(text, encoding="utf-8")
        print(f"wrote {args.file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
