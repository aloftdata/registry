"""Compare a new registry file with the previous one, and report changes that
look like a mistake in a source rather than a change in the world.

Usage: python -m registry.check OLD NEW
Exits with 1 and one line per problem when there is any.
"""

import json
import sys
from math import asin, cos, radians, sin, sqrt

# Radars are decommissioned one at a time; many at once is a broken source.
MAX_REMOVED = 5
# Positions get corrected by metres. Further is another site, or swapped coordinates.
MAX_MOVE_KM = 1


def distance_km(a: list[float], b: list[float]) -> float:
    """Great-circle distance between two [longitude, latitude] pairs."""
    lon1, lat1, lon2, lat2 = map(radians, [*a, *b])
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def problems(old: dict, new: dict) -> list[str]:
    """What a person should look at before the new file replaces the old one."""
    before = {f["properties"]["deployment_id"]: f for f in old["features"]}
    after = {f["properties"]["deployment_id"]: f for f in new["features"]}
    found = []
    removed = sorted(before.keys() - after.keys())
    if len(removed) > MAX_REMOVED:
        found.append(f"{len(removed)} deployments disappeared: {', '.join(removed)}")
    for key in sorted(before.keys() & after.keys()):
        moved = distance_km(before[key]["geometry"]["coordinates"], after[key]["geometry"]["coordinates"])
        if moved > MAX_MOVE_KM:
            found.append(f"{key} moved by {moved:.1f} km")
        was, now = (f[key]["properties"].get("country") for f in (before, after))
        if was != now:
            found.append(f"{key} changed country: {was} -> {now}")
    return found


def main() -> None:
    old, new = (json.load(open(path, encoding="utf-8")) for path in sys.argv[1:3])
    found = problems(old, new)
    print("\n".join(found) or "no problems")
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
