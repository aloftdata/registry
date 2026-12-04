"""Describe in words what changed between two registry files, as Markdown.

Usage: python -m registry.summary OLD NEW
Used as the text of the nightly pull request, so that a reviewer reads
"nldhl-1: elevation 52 -> 51" instead of a JSON diff.
"""

import json
import sys

from registry.check import problems


def _values(feature: dict) -> dict:
    """Everything that can change on a deployment, position included."""
    return {**feature["properties"], "position": feature["geometry"]["coordinates"]}


def summary(old: dict, new: dict) -> str:
    before = {f["properties"]["deployment_id"]: _values(f) for f in old["features"]}
    after = {f["properties"]["deployment_id"]: _values(f) for f in new["features"]}
    lines = []
    found = problems(old, new)
    if found:
        lines += ["**To check before merging:**", *(f"- {problem}" for problem in found), ""]
    for title, keys in (("Added", after.keys() - before.keys()), ("Removed", before.keys() - after.keys())):
        if keys:
            names = (f"- {key} ({(after | before)[key].get('location')})" for key in sorted(keys))
            lines += [f"**{title} ({len(keys)}):**", *names, ""]
    changed = []
    for key in sorted(before.keys() & after.keys()):
        for field in sorted(before[key].keys() | after[key].keys()):
            was, now = before[key].get(field), after[key].get(field)
            if was != now:
                changed.append(f"- {key}: {field} {json.dumps(was)} -> {json.dumps(now)}")
    if changed:
        lines += [f"**Changed ({len(changed)}):**", *changed, ""]
    return "\n".join(lines) or "No changes.\n"


if __name__ == "__main__":
    old, new = (json.load(open(path, encoding="utf-8")) for path in sys.argv[1:3])
    print(summary(old, new))
