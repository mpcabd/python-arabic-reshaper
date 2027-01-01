## Python Arabic Reshaper

[![CI](https://github.com/mpcabd/python-arabic-reshaper/actions/workflows/ci.yml/badge.svg)](https://github.com/mpcabd/python-arabic-reshaper/actions/workflows/ci.yml)

Reconstruct Arabic sentences to be used in applications that don't support
Arabic script.

Works with Python 3.x

## Description

Arabic script is very special with two essential features:

1. It is written from right to left.
2. The characters change shape according to their surrounding characters.

So when you try to print text written in Arabic script in an application
– or a library – that doesn’t support Arabic you’re pretty likely to end up
with something that looks like this:

![Arabic text written from left to right with no reshaping](https://raw.githubusercontent.com/mpcabd/python-arabic-reshaper/master/docs/images/not-reshaped-ltr.png)

We have two problems here, first, the characters are in the isolated form,
which means that every character is rendered regardless of its surroundings,
and second is that the text is written from left to right.

To solve the latter issue all we have to do is to use the
[Unicode bidirectional algorithm](http://unicode.org/reports/tr9/), which is
implemented purely in Python in
[python-bidi](https://github.com/MeirKriheli/python-bidi).
If you use it you’ll end up with something that looks like this:

![Arabic text written from right to left with no reshaping](https://raw.githubusercontent.com/mpcabd/python-arabic-reshaper/master/docs/images/not-reshaped-rtl.png)

The only issue left to solve is to reshape those characters and replace them
with their correct shapes according to their surroundings. Using this library
helps with the reshaping so we can get the proper result like this:

![Arabic text written from right to left with reshaping](https://raw.githubusercontent.com/mpcabd/python-arabic-reshaper/master/docs/images/reshaped-rtl.png)

## Do you need this library?

This library predates widespread access to real text shaping engines. Today,
[HarfBuzz](https://harfbuzz.github.io/) is the standard way to shape Arabic
text, and it is available in Python through
[uharfbuzz](https://github.com/harfbuzz/uharfbuzz), and inside Pillow when it
is built with [libraqm](https://github.com/HOST-Oman/libraqm).

`arabic-reshaper` works by replacing letters with their
[Unicode Presentation Forms](https://en.wikipedia.org/wiki/Arabic_Presentation_Forms-B)
(U+FB50–U+FEFF), which any font-aware renderer can draw as plain characters.
HarfBuzz instead picks glyphs using the font's own OpenType rules, and leaves
your text untouched.

### Use HarfBuzz when you can

If your rendering pipeline can use a real shaper, prefer it. You will get:

* **Correct diacritics:** Harakat are positioned by the font (GPOS), instead of
  being deleted or shifted.
* **All the font's ligatures and alternates:** Not just the ligatures Unicode
  encodes, plus contextual and stylistic features (`calt`, `salt`, `ss01`, …).
* **Every Arabic-script language:** Letters with no presentation-form
  codepoints (used in Kurdish, Urdu, Pashto, Sindhi and others) shape
  correctly, because HarfBuzz doesn't depend on them.
* **Text that stays text:** Presentation forms break searching, copy-paste,
  screen readers and Unicode normalization. HarfBuzz only changes glyphs, not
  the string.

For example, with Pillow you can check `PIL.features.check('raqm')`. If it
returns `True`, pass the original text straight to `ImageDraw.text(...)` and
Pillow will shape it and handle direction for you, with no reshaping or bidi
step needed. Don't pass it reshaped text: it will be shaped and reordered twice,
and come out reversed with broken letter joining.

### Use this library when you can't

`arabic-reshaper` is still the right tool when:

* **Your renderer only maps characters to glyphs:** For example Pillow
  without libraqm, some plotting, PDF, GUI and game libraries (depending on
  their version and build), terminals, and embedded displays such as LCDs and
  thermal printers.
* **You need the shaped result as a string:** For example to send to a device,
  file format or API that only accepts text, not glyph IDs.
* **You can't install native dependencies:** This library is pure Python with
  no required dependencies.
* **Your font only has presentation-form glyphs:** Some older or legacy fonts
  have no OpenType shaping tables, so a shaper has nothing to work with.

In these cases you will usually also need
[python-bidi](https://github.com/MeirKriheli/python-bidi) to put the reshaped
text in visual (right-to-left) order, as shown in the example below.

## Installation

    pip install --upgrade arabic-reshaper

If you're using Anaconda you can use

    conda install -c mpcabd arabic-reshaper

## Usage

```python
import arabic_reshaper

text_to_be_reshaped = 'اللغة العربية رائعة'
reshaped_text = arabic_reshaper.reshape(text_to_be_reshaped)
```

### Example using PIL Image

If your Pillow build has libraqm support (`PIL.features.check('raqm')` returns
`True`), you don't need this library to draw Arabic text, see
[Do you need this library?](#do-you-need-this-library). Without libraqm, Pillow
draws each character on its own, so you need to reshape the text first.

For this example to work you need to run `pip install --upgrade arabic-reshaper python-bidi pillow`

```python

import arabic_reshaper

text_to_be_reshaped = 'اللغة العربية رائعة'
reshaped_text = arabic_reshaper.reshape(text_to_be_reshaped)

# At this stage the text is reshaped, all letters are in their correct form
# based on their surroundings, but if you are going to print the text in a
# left-to-right context, which usually happens in libraries/apps that do not
# support Arabic and/or right-to-left text rendering, then you need to use
# get_display from python-bidi.
# Note that this is optional and depends on your usage of the reshaped text.

from bidi.algorithm import get_display
bidi_text = get_display(reshaped_text)

# At this stage the text in bidi_text can be easily rendered in any library
# that doesn't support Arabic and/or right-to-left, so use it as you'd use
# any other string. For example if you're using PIL.ImageDraw.text to draw
# text over an image you'd just use it like this...

from PIL import Image, ImageDraw, ImageFont

# We load Arial since it's a well known font that supports Arabic Unicode
font = ImageFont.truetype('Arial', 40)

image = Image.new('RGBA', (800, 600), (255,255,255,0))
image_draw = ImageDraw.Draw(image)
image_draw.text((10,10), bidi_text, fill=(255,255,255,128), font=font)

# Now the text is rendered properly on the image, you can save it to a file or just call `show` to see it working
image.show()

# For more details on PIL.Image and PIL.ImageDraw check the documentation
# See http://pillow.readthedocs.io/en/5.1.x/reference/ImageDraw.html?#PIL.ImageDraw.PIL.ImageDraw.Draw.text

```

## Settings

You can configure the reshaper to your preferences, it has the following
settings defined:

* `language` (Default: `'Arabic'`): Which letter table to use. `'Arabic'`
works with Arabic, Farsi, Urdu, and most other languages that use Arabic
script. `'Kurdish'` uses forms that match Kurdish fonts, and `'ArabicV2'` is an
alternative Arabic table. Any other value falls back to `'Arabic'`.
* `support_ligatures` (Default: `True`): When this is set to `False`, the
reshaper will not replace any ligatures, otherwise it will replace enabled
ligatures.
* `delete_harakat` (Default: `True`): When this is set to `False` the reshaper
will not delete the harakat from the text, this will result in them showing up
in the reshaped text, you should enable this option if you are going to pass
the reshaped text to `bidi.algorithm.get_display` because it will reverse the
text and you'd end up with harakat applied to the next letter instead of the
previous letter.
* `delete_tatweel` (Default `False`): When this is set to `True` the reshaper
will delete the Tatweel character (U+0640) from the text before reshaping, this
can be useful when you want to support ligatures and don't care about Tatweel
getting deleted.
* `shift_harakat_position` (Default `False`): Whether to shift the Harakat
(Tashkeel) one position so they appear correctly when string is reversed, this
might solve the problem of Tashkeel in some systems, although for `PIL.Image`
for example, this is not needed.
* `support_zwj` (Default `True`): Whether to support ZWJ (`U+200D`) or not.
* `use_unshaped_instead_of_isolated` (Default `False`): Use unshaped form
instead of isolated form, useful in some fonts that are missing the isolated
form of letters.

Besides the settings above, you can enable/disable supported ligatures. For a
full list of supported ligatures and their default status check the file
[reshaper_config.py](https://github.com/mpcabd/python-arabic-reshaper/blob/master/arabic_reshaper/reshaper_config.py).

There are multiple ways that you can configure the reshaper in, choose the one
that suits your deployment:

### Via ArabicReshaper instance `configuration`

Instead of directly using `arabic_reshaper.reshape` function, define an
instance of `arabic_reshaper.ArabicReshaper`, and pass your config dictionary
to its constructor's `configuration` parameter like this:

```python
from arabic_reshaper import ArabicReshaper
configuration = {
    'delete_harakat': False,
    'support_ligatures': True,
    'RIAL SIGN': True,  # Replace ر ي ا ل with ﷼
}
reshaper = ArabicReshaper(configuration=configuration)
text_to_be_reshaped = 'سعر المنتج ١٥٠ ر' + 'يال'  # had to split the string for display
reshaped_text = reshaper.reshape(text_to_be_reshaped)
```

### Via ArabicReshaper instance `configuration_file`

You can separate the configuration from your code, by writing the settings you
want to change in an ini file somewhere in your project, and then you can tell
the reshaper to use your config file, just pass the path to your config file to
its constructor's `configuration_file` parameter like this:

```python
from arabic_reshaper import ArabicReshaper
reshaper = ArabicReshaper(configuration_file='/path/to/your/config.ini')
text_to_be_reshaped = 'سعر المنتج ١٥٠ ر' + 'يال'  # had to split the string for display
reshaped_text = reshaper.reshape(text_to_be_reshaped)
```

Where in you `config.ini` you can have something like this:

```
[ArabicReshaper]
delete_harakat = no
support_ligatures = yes
RIAL SIGN = yes
```

### Via `PYTHON_ARABIC_RESHAPER_CONFIGURATION_FILE` environment variable

Instead of having to rewrite your old code to configure it like above, you can
define an environment variable with the name
`PYTHON_ARABIC_RESHAPER_CONFIGURATION_FILE` and in its value put the full path
to the configuration file. This way the reshape function will pick it
automatically, and you won't have to change your old code.

## Settings based on a TrueType® font

If you intend to render the text in a TrueType® font, you can tell the library
to generate its configuration by reading the font file to figure out what's
supported in the font and what's not.

To use this feature you need to install the library with an extra option
(not necessary when you install it with conda):

    pip install --upgrade arabic-reshaper[with-fonttools]

Then you can use the reshaper like this:

```python
import arabic_reshaper

reshaper = arabic_reshaper.ArabicReshaper(
    arabic_reshaper.config_for_true_type_font(
        '/path/to/true-type-font.ttf',
        arabic_reshaper.ENABLE_ALL_LIGATURES
    )
)
```

This will parse the font file, and figure out what ligatures it supports and enable them,
as well as whether it has isolated forms or `use_unshaped_instead_of_isolated` should be
enabled.

The second parameter to `config_for_true_type_font` can be one of

- `ENABLE_NO_LIGATURES`
- `ENABLE_SENTENCES_LIGATURES`
- `ENABLE_WORDS_LIGATURES`
- `ENABLE_LETTERS_LIGATURES`
- `ENABLE_ALL_LIGATURES` (default)

which controls what ligatures to look for, depending on your usage,
see [ligatures.py](https://github.com/mpcabd/python-arabic-reshaper/blob/master/arabic_reshaper/ligatures.py) to know what ligatures are there.

## Tashkeel/Harakat issue

[Harakat or Tashkeel](http://en.wikipedia.org/wiki/Arabic_diacritics#Tashkil_.28marks_used_as_phonetic_guides.29)
might not show up properly in their correct place, depending on the application
or the library that is doing the rendering for you, so you might want to enable
the `shift_harakat_position` option if you face this problem.

## Text with ANSI color codes

`get_display` from python-bidi treats ANSI escape codes as ordinary text and
reorders them, which breaks them. A code in the middle of a word also stops the
letters around it from joining. Split the text on the codes first, then reshape
and reorder each part on its own.

## License

This work is licensed under
[MIT License](https://opensource.org/licenses/MIT).

## Demo

Online Arabic Reshaper: http://pydj.mpcabd.xyz/arabic-reshaper/

## Download

https://github.com/mpcabd/python-arabic-reshaper/tarball/master

## Version History

### 3.2.0

Ligature and harakat fixes.

* Text with a ZWJ (U+200D) before a ligature no longer raises `IndexError` or
  misses the ligature. See #108. Thanks @alialrikabi313
* Disabling every ligature no longer raises `KeyError`. This also happened with
  `config_for_true_type_font` and fonts that have no ligature glyphs. See #109.
  Thanks @muradpasha2003
* A ligature that overlaps another one with no usable form is no longer missed.
  See #86, #87. Thanks @jurajmichalak1
* `shift_harakat_position` keeps the harakat with their ligature. See #111.
  Thanks @AndreLBGit
* Harakat in U+0897–U+089F and U+08CA–U+08D3 are recognised, and no longer
  break the joining of the letters around them. See #63, #107.
  Thanks @anqorithm
* U+08E2 (disputed end of ayah) is not a haraka, so `delete_harakat` keeps it.
  See #107.
* **Output changes** for text with a ZWJ, the harakat above or U+08E2, and when
  using `shift_harakat_position` or enabling more ligatures than the default.

### 3.1.0

Kurdish fixes and Python 3.15 support.

* Kurdish (`language: 'Kurdish'`):
  * Added `ڵ` (U+06B5, lam with small v), which was left unshaped. See #67, #104.
  * Added `ڕ` (U+0695, reh with small v below), which was left unshaped. See #106.
  * `ه` (heh) now uses the right glyph in each position. Before, every form
    used the medial glyph, so word-initial and final heh had a stray
    connecting stroke. See #106.
  * Standalone `ح` (hah) no longer maps to U+FEA1, which Kurdish fonts don't
    have, so it is drawn again. See #106.
  * Standalone `ێ` no longer uses the final-form glyph. See #106.
  * The Kurdish forms are checked against the Sarchia and Unikurd Web fonts.
    **Output changes** for text with `ه`, `ح`, `ێ`, `ڵ` or `ڕ`.
* Supports and tests on Python 3.15.
* `arabic_reshaper.__version__` reports the right version again (it said 3.0.0).

### 3.0.1

* Modernised packaging: migrated from `setuptools` to `hatchling` via `pyproject.toml`
* Dropped support for Python < 3.10
* Switched CI from Travis CI to GitHub Actions
* Added type hints and improved test coverage for font configuration
* Removed obsolete Anaconda publishing scripts

### 3.0.0
* Stop supporting Python 2.7
* Remove dependency on `future`. See #88.

### 2.1.4

* Fix unparseable version bound for `fonttools` under Python 2

### 2.1.3

* Remove dependency on `__version__.py` and `default-config.ini` files, as they were causing problems for people who package their apps using pyinstaller or buildozer.

### 2.1.1

* Fix a warning. See #57. Thanks @fbernhart

### 2.1.0

* Added support for settings based on a TrueType® font

### 2.0.14

* New option `use_unshaped_instead_of_isolated` to get around some fonts missing the isolated form for letters.

### 2.0.13

**BROKEN** please make sure not to use this version.

### 2.0.12

* Updated letters and ligatures
* New option `shift_harakat_position` to try to get around the Tashkeel problem

### 2.0.11

* Proper support for ZWJ

### 2.0.10

* Fix Shadda ligatures

### 2.0.9

* Added support for ZWJ (Zero-width Joiner) (U+200D)

### 2.0.8

* Added `delete_tatweel`
* Added more test cases

### 2.0.7

* Fix tests for Python 2.7

### 2.0.6

* Fixed a bug with Harakat breaking the reshaping
* Wrote two small unit tests, more to come
* Moved letters and ligatures to separate files for readability/maintainability
* Moved package to its own folder for readability/maintainability

### 2.0.5

Fix error message formatting

### 2.0.4

Fix error message formatting

### 2.0.3

Use `Exception` instead of `Error`.

### 2.0.2

Use `pkg_resources.resource_filename` instead of depending on `__file__` to access `default-config.ini`.

### 2.0.1

Include default-config.ini in setup.py

### 2.0.0

* Totally rewrote the code;
* Faster and better performance;
* Added the ability to configure and customise the reshaper.

### 1.0.1

* New glyphs for Farsi;
* Added setup.py;
* Bugfixes.

### 1.0

* Ported [Better Arabic Reshaper](https://github.com/agawish/Better-Arabic-Reshaper/)
to Python.

## Contact

Abdullah Diab (mpcabd)
Email:  mpcabd@gmail.com
Blog:   http://mpcabd.xyz

For more info visit my blog
[post here](http://mpcabd.xyz/python-arabic-text-reshaper/)
