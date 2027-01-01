import unittest

from arabic_reshaper import ArabicReshaper
from arabic_reshaper.ligatures import LIGATURES


class TestOverlappingLigatures(unittest.TestCase):
    """See #86. A ligature with no usable form must not hide the one that
    starts at its second letter.
    """

    def setUp(self):
        self.reshaper = ArabicReshaper({name: True for name, _ in LIGATURES})

    def test_meem_yeh_noon(self):
        # initial meem, final yeh-noon
        self.assertEqual(
            '\ufee3\ufc94', self.reshaper.reshape('\u0645\u064a\u0646')
        )

    def test_beh_noon_reh(self):
        # initial beh, final noon-reh
        self.assertEqual(
            '\ufe91\ufc8a', self.reshaper.reshape('\u0628\u0646\u0631')
        )


if __name__ == '__main__':
    unittest.main()
