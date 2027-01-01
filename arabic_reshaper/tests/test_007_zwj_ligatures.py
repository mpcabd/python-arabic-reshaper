# -*- coding: utf-8 -*-

import unittest

import arabic_reshaper
from arabic_reshaper import ArabicReshaper


class TestLigaturesWithZWJ(unittest.TestCase):
    """ZWJ (U+200D) is dropped from the output, so it must not shift the
    positions at which ligatures are searched.
    """

    def test_lam_alef_after_zwj_does_not_raise(self):
        # kaf, ZWJ, lam, alef: raised IndexError with the default config
        self.assertEqual(
            'ﻛﻼ',
            arabic_reshaper.reshape('ك‍لا'),
        )

    def test_lam_alef_after_zwj_is_still_a_ligature(self):
        # Without the fix the lam-alef came out as three unligated glyphs.
        with_zwj = arabic_reshaper.reshape(
            'ب‍ب كلا بب'
        )
        without_zwj = arabic_reshaper.reshape(
            'بب كلا بب'
        )
        self.assertEqual(without_zwj, with_zwj)

    def test_zwj_is_handled_when_zwj_support_is_off(self):
        reshaper = ArabicReshaper({'support_zwj': False})
        self.assertEqual(
            'ﻛﻼ', reshaper.reshape('ك‍لا')
        )


if __name__ == '__main__':
    unittest.main()
