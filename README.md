# brailleSCAD

**Braille for OpenSCAD with Automatic Contraction**

A library for OpenSCAD to create braille text with automatic
contractions.  Requires the BOSL2 library.  Supported tables:
- `en-us-g2.scad`: English Grade 2 (EBAE, contracted)
- `en-us-g1.scad`: English Grade 1 (uncontracted)
- `de-g1.scad`: German Grade 1 (Deutsche Vollschrift, BSKDL)  

A common misconception is that braille represents English, and other
languages, by a simple mapping between the letters of the Roman
alphabet.  In fact, the situation is much more complicated.
An extensive system of language dependent contractions makes braille
writing more compact.  Braille is almost always written in this
contracted form.  

This library makes use of liblouis, a standard braille contraction
library, to provide contraction rules for representing English and
German in braille.  Contraction is fully automatic from text in your
OpenSCAD code.

## Quick Start

Include BOSL2, one transcription table, and `braille.scad` (the table must be included **before** `braille.scad`):

```openscad
include <BOSL2/std.scad>
include <brailleSCAD/en-us-g2.scad> // or en-us-g1.scad / de-g1.scad
include <brailleSCAD/braille.scad>

braille("Hello World!", method="en-us-g2", $fn=24);
```

German Grade 1 (*Deutsche Vollschrift* — omits capitalization markers by default for compact signage; pass `use_caps=true` to include them, and `size="marburg"` for DIN 32976 / Marburg Medium dimensions):

```openscad
include <BOSL2/std.scad>
include <brailleSCAD/de-g1.scad>
include <brailleSCAD/braille.scad>

braille("Hallo Welt!", method="de-g1", size="marburg", dot_height=0.6, max_chars=24, $fn=24);
```

Ready-to-open examples are located in `examples/`:
- `examples/hello_world_sign.scad` (English Grade 2 sign with auto-sizing, tactile orientation notch, optional parallel Latin text, and keychain/mounting options)
- `examples/hallo_welt_schild.scad` (German Grade 1 / Marburg Medium sign with Lesekerbe, optional parallel Latin text, and keychain/mounting options)
- `examples/chained_rows.scad` (Multi-line vertical sign with `cone` dots for FDM printing)
- `examples/unicode_and_dots.scad` (Unicode Braille and raw numeric dot patterns)

![Hello World Braille sign in OpenSCAD](media/openscad_sample.png)

## Documentation

You can find the brailleSCAD library documentation at
[https://github.com/BelfrySCAD/brailleSCAD/wiki/TOC](https://github.com/BelfrySCAD/brailleSCAD/wiki/TOC)

## Installation

1. Download the .zip or .tar.gz release file for this library.  Currently you should be able to find this at https://github.com/BelfrySCAD/brailleSCAD/archive/refs/heads/main.zip
2. Unpack it. Make sure that you unpack the whole file structure. Some zipfile unpackers call this option "Use folder names". It should create a `brailleSCAD-main` directory with the library files within it.  
3. Rename the unpacked main directory to `brailleSCAD`.
4. Move the `brailleSCAD` directory into the appropriate OpenSCAD library directory.  The library directory may be on the list below, but for SNAP or other prepackaged installations, it is probably somewhere else.  To find it, run OpenSCAD and select Help&rarr;Library Info, and look for the entry that says "User Library Path".  This is your default library directory.  You may choose to change it to something more convenient by setting the environment variable OPENSCADPATH.  Using this variable also means that all versions of OpenSCAD you install will look for libraries in the same location.  
    - Windows: `My Documents\OpenSCAD\libraries\`
    - Linux: `$HOME/.local/share/OpenSCAD/libraries/`
    - macOS: `$HOME/Documents/OpenSCAD/libraries/`
5. If you don't have the BOSL2 library then download it and install it in the same way from https://github.com/BelfrySCAD/BOSL2/archive/refs/heads/master.zip
6. Restart OpenSCAD.

## Testing

The repository includes an automated `pytest` suite managed via `uv` that verifies OpenSCAD transcription, geometry, visual PNG dot decoding, and the Perl table converter:

```bash
uv run pytest -v
```

Visual test cases for each language (`de-g1`, `en-us-g2`, `en-us-g1`) are defined in `tests/visual_cases.json` and save their verification PNGs in `test_output/<language>/`. To also export ready-to-print `.stl` plaques (with tactile orientation notch) into `test_output/<language>/`, run:

```bash
uv run pytest tests/test_visual_braille.py --export-stl -v
```

Differential tests against `liblouis` (`tests/test_liblouis_diff.py` for both `en-us-g2` and `de-g1`) run automatically when `lou_translate` is installed (and in GitHub Actions CI). You can also decode any top-down orthographic Braille PNG from the command line:

```bash
uv run python tests/braille_image.py path/to/image.png <cell_count> [small|large|marburg]
```


