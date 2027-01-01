import unittest

from arabic_reshaper import ArabicReshaper, reshape
from arabic_reshaper.ligatures import LIGATURES

NO_LIGATURES = {name: False for name, _ in LIGATURES}


class TestEveryLigatureDisabled(unittest.TestCase):
    """See #109."""

    def test_same_as_support_ligatures_off(self):
        text = '\u0633\u0644\u0627\u0645'
        self.assertEqual(
            ArabicReshaper({'support_ligatures': False}).reshape(text),
            ArabicReshaper(NO_LIGATURES).reshape(text),
        )


class TestExpectedBehaviour(unittest.TestCase):
    """Reports that turned out not to be bugs in the reshaper."""

    def test_markup_is_unchanged(self):
        # See #96
        text = '<!-- <map "id="FPMap2" "> -->'
        self.assertEqual(text, reshape(text))

    def test_ansi_codes_around_a_word_are_kept(self):
        # See #65
        word = '\u062d\u0631'
        self.assertEqual(
            '\x1b[31m' + reshape(word) + '\x1b[0m',
            reshape('\x1b[31m' + word + '\x1b[0m'),
        )

    def test_support_ligatures_is_a_configuration_setting(self):
        # See #98
        lam_alef = '\u0644\u0627'
        self.assertEqual(
            '\ufefb',
            ArabicReshaper({'support_ligatures': True}).reshape(lam_alef),
        )
        self.assertEqual(
            '\ufedf\ufe8e',
            ArabicReshaper({'support_ligatures': False}).reshape(lam_alef),
        )


if __name__ == '__main__':
    unittest.main()
