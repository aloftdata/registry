import copy

from registry.summary import summary

from test_check import collection


def test_summary_names_what_was_added_removed_and_changed():
    """The summary is the text of the nightly pull request. A reviewer must be
    able to tell from it alone which radars came, went or changed, and how,
    without reading a JSON diff of a 150 kB file.
    """
    old = collection()
    new = copy.deepcopy(old)
    gone = new["features"].pop(0)["properties"]["deployment_id"]
    kept = new["features"][0]["properties"]
    kept["elevation"] = 999
    added = copy.deepcopy(new["features"][0])
    added["properties"] |= {"deployment_id": "zznew-1", "location": "Newtown"}
    new["features"].append(added)

    text = summary(old, new)
    assert "**Added (1):**\n- zznew-1 (Newtown)" in text
    assert f"**Removed (1):**\n- {gone} (" in text
    assert f"- {kept['deployment_id']}: elevation " in text and "-> 999" in text
    assert "To check before merging" not in text


def test_summary_puts_sanity_problems_first():
    """What the sanity checks flag is what the reviewer must not miss, so it
    comes before the routine list of changes.
    """
    old = collection()
    new = copy.deepcopy(old)
    new["features"][0]["geometry"]["coordinates"].reverse()
    text = summary(old, new)
    assert text.startswith("**To check before merging:**\n- ")
    assert "moved by" in text.splitlines()[1]


def test_summary_of_identical_files_says_so():
    """The harvest opens no pull request when nothing changed, but a manual
    run of the command must still give an answer rather than an empty line.
    """
    assert summary(collection(), collection()) == "No changes.\n"
