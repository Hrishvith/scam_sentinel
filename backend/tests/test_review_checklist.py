"""The native-speaker checklist must show exactly what the app says now (regenerate with make_review_checklist.py)."""
import make_review_checklist as m


def test_review_checklist_matches_the_app():
    assert m.OUT.read_text(encoding="utf-8") == m.build(), "run: python make_review_checklist.py"


def test_review_checklist_covers_kannada_and_hindi_everywhere():
    text = m.build()
    for heading in ("Spoken warnings", "Practice quiz lines", "Real scams page", "Simulated call lines"):
        assert text.count(heading) == 2, heading                      # once for Kannada, once for Hindi
    assert "ಇದು ಸರಿಯಲ್ಲ" in text and "यह सही नहीं है" in text
