import copy

from registry.adapters import opera
from registry.check import MAX_REMOVED, problems
from registry.merge import merge

from test_opera import SAMPLE


def collection():
    return merge(opera.parse(SAMPLE), [])


def many(count):
    """A collection of `count` copies of one deployment, each with its own id."""
    template = collection()["features"][0]
    features = []
    for index in range(count):
        feature = copy.deepcopy(template)
        feature["properties"]["deployment_id"] = f"xx{index}-1"
        features.append(feature)
    return {"type": "FeatureCollection", "features": features}


def test_unchanged_and_small_changes_pass():
    """Most nights nothing changes, and real changes are small: a new radar, one
    decommissioned, a position corrected by a few metres. None of these may
    raise a flag, or the check is ignored within a week.
    """
    old = collection()
    assert problems(old, copy.deepcopy(old)) == []
    new = copy.deepcopy(old)
    new["features"][0]["geometry"]["coordinates"][0] += 0.0001
    del new["features"][1]
    assert problems(old, new) == []


def test_many_deployments_disappearing_is_reported():
    """A source that returns a truncated or empty list would otherwise wipe
    radars off the published map. Up to the limit is accepted, one more is not.
    """
    old = many(MAX_REMOVED + 2)
    at_limit = {**old, "features": old["features"][MAX_REMOVED:]}
    over_limit = {**old, "features": old["features"][MAX_REMOVED + 1 :]}
    assert problems(old, at_limit) == []
    assert len(problems(old, over_limit)) == 1
    assert "disappeared" in problems(old, over_limit)[0]


def test_a_large_move_is_reported():
    """Swapped or mistyped coordinates in a source put a radar in another
    country or in the sea; the widget would show it there without complaint.
    """
    old = collection()
    new = copy.deepcopy(old)
    new["features"][0]["geometry"]["coordinates"].reverse()
    (problem,) = problems(old, new)
    assert problem.startswith(f"{old['features'][0]['properties']['deployment_id']} moved by")


def test_a_country_change_is_reported():
    """A radar does not change country. When a code does, the source has most
    likely reused or mixed up a code, and datasets linked to it would follow.
    """
    old = collection()
    new = copy.deepcopy(old)
    new["features"][0]["properties"]["country"] = "Atlantis"
    (problem,) = problems(old, new)
    assert "changed country" in problem
