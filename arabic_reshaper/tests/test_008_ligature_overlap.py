from arabic_reshaper import ArabicReshaper, default_reshaper
from arabic_reshaper.ligatures import LIGATURES
from arabic_reshaper.letters import ISOLATED, LETTERS_ARABIC

ALL_LIGATURES = {name: True for name, _ in LIGATURES}

BEH_INITIAL = LETTERS_ARABIC['\u0628'][1]

# Forms taken from the ligature table itself so the test states the expected
# ligature, not a copy of the glyph code.
LIGATURE_FORMS = dict(LIGATURES)


def _form(name, index):
    return LIGATURE_FORMS[name][1][index]


def test_ligature_behind_a_skipped_candidate_is_applied():
    """A candidate whose form is missing must not hide a shorter ligature.

    In 'بنر' the beh+noon ligature matches first but has no initial form, so
    the noon+reh ligature that starts one character later must still apply.
    """
    reshaper = ArabicReshaper(ALL_LIGATURES)
    assert reshaper.reshape('\u0628\u0646\u0631') == (
        BEH_INITIAL + _form('ARABIC LIGATURE NOON WITH REH', 3)
    )


def test_ligature_after_a_skipped_candidate_is_applied():
    reshaper = ArabicReshaper(ALL_LIGATURES)
    assert reshaper.reshape('\u0628\u064a\u0646') == (
        BEH_INITIAL + _form('ARABIC LIGATURE YEH WITH NOON', 3)
    )


def test_applied_ligature_still_consumes_its_span():
    reshaper = ArabicReshaper(ALL_LIGATURES)
    assert reshaper.reshape('\u0627\u0644\u0644\u0647') == _form(
        'ARABIC LIGATURE ALLAH', 0
    )


def test_default_configuration_unchanged():
    assert default_reshaper.reshape('\u0627\u0644\u0633\u0644\u0627\u0645 \u0639\u0644\u064a\u0643\u0645') == (
        '\ufe8d\ufedf\ufeb4\ufefc\ufee1 \ufecb\ufee0\ufef4\ufedc\ufee2'
    )
