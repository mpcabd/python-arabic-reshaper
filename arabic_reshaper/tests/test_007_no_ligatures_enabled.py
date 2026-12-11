import arabic_reshaper
from arabic_reshaper import ArabicReshaper
from arabic_reshaper.ligatures import LIGATURES

TEXT = 'السلام عليكم'


def _all_ligatures_disabled():
    return {name: False for name, _ in LIGATURES}


def test_reshape_with_every_ligature_disabled():
    """A config that disables each ligature but keeps support_ligatures on
    must reshape text the same way as turning ligatures off entirely."""
    reshaper = ArabicReshaper(configuration={
        'support_ligatures': True,
        **_all_ligatures_disabled(),
    })
    expected = ArabicReshaper(configuration={'support_ligatures': False})
    assert reshaper.reshape(TEXT) == expected.reshape(TEXT)


def test_default_reshaper_unaffected():
    assert arabic_reshaper.reshape(TEXT) == 'ﺍﻟﺴﻼﻡ ﻋﻠﻴﻜﻢ'
