import json

import jsonschema

from registry.build import OUTPUT, dump
from registry.merge import SCHEMA


def test_committed_output_is_valid_and_in_canonical_form():
    """The committed file is what gets published. An edit by hand, or a schema
    change without a rebuild, must not leave a file the widget cannot read; and
    a file not in the build's own form would show a diff on the next build.
    """
    text = OUTPUT.read_text(encoding="utf-8")
    collection = json.loads(text)
    jsonschema.validate(collection, json.loads(SCHEMA.read_text(encoding="utf-8")))
    assert dump(collection) == text
    ids = [feature["properties"]["deployment_id"] for feature in collection["features"]]
    assert ids == sorted(set(ids))
