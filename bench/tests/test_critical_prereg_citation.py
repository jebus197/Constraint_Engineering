"""T09 — the live work queue and RECOVERY must CITE the frozen critical-severity
pre-registration, not just name the threshold.

`CRITICAL_SEVERITY_THRESHOLD = 0.7` is the operational proxy for a
consequence-based rubric that was pre-registered and FROZEN on 2026-05-18 at
``bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-05-18.md``. Before this
pin, the two live documents that carry the threshold as an open item named the
number and the ruling but never the pre-registration, so an agent reading either
one could move the float without knowing a frozen pre-registration governs it.

These tests assert the citation sits NEXT TO the critical-severity item (not
merely somewhere in a 220 KB file), that the cited file is on disk, that it is
marked frozen, and that the number it encodes still matches the runner's
constant. Offline: filesystem reads only.
"""

from __future__ import annotations

import pathlib

import pytest

REPO = pathlib.Path(__file__).resolve().parents[2]
PREREG_REL = "bench/exp40_baseline/CRITICAL_DEFINITION_PREREG_2026-05-18.md"
PREREG = REPO / PREREG_REL
QUEUE = REPO / "experimental_notes" / "OUTSTANDING_QUEUE_to_BR2.md"
RECOVERY = REPO / "resources" / "RECOVERY.md"
RUNNER = REPO / "bench" / "reference_runner_v3.py"

WINDOW = 12  # lines either side of the critical-severity item


def _cites_near(doc: pathlib.Path, anchor: str) -> bool:
    """True if PREREG_REL appears within WINDOW lines of any `anchor` line."""
    lines = doc.read_text(encoding="utf-8").splitlines()
    hits = [i for i, ln in enumerate(lines) if anchor in ln]
    assert hits, f"{doc.name} no longer mentions {anchor!r}"
    for i in hits:
        block = "\n".join(lines[max(0, i - WINDOW): i + WINDOW + 1])
        if PREREG_REL in block:
            return True
    return False


class TestThePreRegistrationExistsAndGoverns:
    def test_file_is_on_disk(self):
        assert PREREG.is_file(), f"cited pre-registration missing: {PREREG_REL}"

    def test_it_is_frozen_and_encodes_the_threshold(self):
        text = PREREG.read_text(encoding="utf-8")
        assert "FROZEN" in text, "the cited file must be the frozen pre-registration"
        assert "CRITICAL_SEVERITY_THRESHOLD = 0.7" in text

    def test_the_runner_constant_still_matches_what_is_cited(self):
        """The runner's LIVE value must equal the frozen pre-registration's.

        ★ CONVERTED FROM A SOURCE-TEXT MATCH, 2026-11-26. It asserted the exact
        string `CRITICAL_SEVERITY_THRESHOLD = 0.7` appeared in the runner, which
        held only while the value was a typed literal. On 2026-11-26 it became
        `_derive_critical_cut()` so the number could carry its provenance and
        move with the domain -- his ruling -- and this guard then accused the
        repair. Its own comment states the intent exactly: *if the constant ever
        moves, the citation is a lie*. That is a claim about the VALUE, not about
        how the value is spelled, so the comparison is now on the value.

        `execute-do-not-grep`: a text assertion cannot follow a door when it
        moves, and it punishes the repair. The pre-registration is still read as
        TEXT, because it is a FROZEN document and its spelling is the thing
        being cited.
        """
        import importlib
        import re as _re

        cited = _re.search(r"CRITICAL_SEVERITY_THRESHOLD\s*=\s*([\d.]+)",
                           PREREG.read_text(encoding="utf-8"))
        assert cited, "the frozen pre-registration no longer states a threshold"

        runner = importlib.import_module("bench.reference_runner_v3")
        live = getattr(runner, "CRITICAL_SEVERITY_THRESHOLD", None)
        assert isinstance(live, (int, float)), (
            f"the runner no longer exposes a numeric threshold: {live!r}")
        assert float(live) == float(cited.group(1)), (
            f"the runner decides at {live} while the frozen pre-registration "
            f"cites {cited.group(1)}, so the citation is a lie")

        #: AND THE PROVENANCE MUST EXIST, which is what the repair bought. A
        #: bare number equal to the cited one is indistinguishable from the
        #: frozen constant it replaced; the provenance is what tells them apart.
        prov = getattr(runner, "CRITICAL_SEVERITY_PROVENANCE", "")
        assert prov and "CVSS" in prov, (
            f"the threshold carries no provenance: {prov!r}")


@pytest.mark.parametrize(
    "doc, anchor",
    [
        (QUEUE, "critical-severity"),
        (RECOVERY, "critical-severity ceiling"),
    ],
    ids=["outstanding_queue", "recovery"],
)
class TestBothLiveDocumentsCiteIt:
    def test_path_is_cited_beside_the_open_item(self, doc, anchor):
        assert _cites_near(doc, anchor), (
            f"{doc.name}: the critical-severity item must cite {PREREG_REL} so the "
            "0.7 float cannot be moved without seeing the frozen pre-registration"
        )

    def test_citation_resolves_on_disk(self, doc, anchor):
        text = doc.read_text(encoding="utf-8")
        assert PREREG_REL in text
        assert (REPO / PREREG_REL).is_file()
