"""A prompt template change must come with a TEMPLATE_VERSION bump (backlog #17).

Runs are grouped and compared by template_version. Changing INSTRUCTIONS without bumping it
mixes two prompt templates under one label. If this test fails after an intended change,
bump TEMPLATE_VERSION and add the new pair below, keeping the old ones.
"""

from howldream.engine import INSTRUCTIONS, TEMPLATE_VERSION, digest

KNOWN = {
    "line_experiment/v3": "a81c2b67859b6b0bc8ad9ee0257b8ae5ebe6a7fb7b61e42b9cb9be5de29a28c4",
}


def test_template_hash_matches_its_version():
    assert TEMPLATE_VERSION in KNOWN, f"add {TEMPLATE_VERSION!r} with its template hash"
    assert digest(INSTRUCTIONS) == KNOWN[TEMPLATE_VERSION], (
        "INSTRUCTIONS changed: bump TEMPLATE_VERSION and record the new hash"
    )
