"""Optional differential tests comparing brailleSCAD against liblouis lou_translate."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

import pytest

from conftest import OpenSCADRunner


CORPUS_EN_US_G2: tuple[str, ...] = (
    "This is a test.",
    "The value 44 is smaller than 132.",
    "Look look LOOK LOOk",
    "Hello World!",
    "and the",
    "for the",
    "to 5",
    "greyhound",
    "(test)",
)


def _unicode_braille_to_dots(braille_str: str) -> list[int]:
    """Convert a Unicode braille string (U+2800..U+283F) into brailleSCAD dot numbers.

    :param braille_str: Unicode braille output from ``lou_translate``.
    :return: List of dot-number integers (0 for blank cell).
    """
    result: list[int] = []
    for ch in braille_str:
        if ch == " ":
            result.append(0)
            continue
        code = ord(ch) - 0x2800
        if not 0 <= code <= 0x3F:
            raise ValueError(f"Unexpected non-6-dot braille char: {ch!r} (U+{ord(ch):04X})")
        if code == 0:
            result.append(0)
            continue
        digits = "".join(str(bit + 1) for bit in range(6) if code & (1 << bit))
        result.append(int(digits))
    return result


def _lou_translate(lou_translate_bin: Path, table: str, text: str) -> list[int]:
    """Run ``lou_translate`` and return the resulting dot-number list.

    :param lou_translate_bin: Path to ``lou_translate``.
    :param table: liblouis table specification (e.g. ``unicode.dis,en-us-g2.ctb``).
    :param text: Input text to transcribe.
    :return: List of dot-number integers.
    """
    proc = subprocess.run(
        [str(lou_translate_bin), f"unicode.dis,{table}"],
        input=f"{text}\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=15,
        check=True,
    )
    return _unicode_braille_to_dots(proc.stdout.rstrip("\r\n"))


CORPUS_DE_G1: tuple[str, ...] = (
    "Türe",
    "Hallo Welt!",
    "Schule",
    "Öffnungszeiten",
    "büro 12",
)


@pytest.mark.parametrize("text", CORPUS_EN_US_G2)
def test_en_us_g2_matches_liblouis(
    lou_translate_bin: Path,
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
    text: str,
) -> None:
    """Compare braille_transcribe() output against official liblouis en-us-g2.ctb.

    :param lou_translate_bin: Path to ``lou_translate``.
    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    :param text: Input sentence to compare.
    """
    expected = _lou_translate(lou_translate_bin, "en-us-g2.ctb", text)
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    script = f"""
include <BOSL2/std.scad>
include <en-us-g2.scad>
include <braille.scad>

echo(braille_transcribe("{escaped}"));
cube(1);
"""
    result = openscad_runner.run_script(script, tmp_path, name="diff_case.scad")
    assert not result.failed, f"OpenSCAD failed: errors={result.errors}\n{result.stderr}"
    assert result.echos, "No ECHO output captured from OpenSCAD"
    actual = json.loads(result.echos[0])
    assert actual == expected


@pytest.mark.parametrize("text", CORPUS_DE_G1)
def test_de_g1_matches_liblouis(
    lou_translate_bin: Path,
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
    text: str,
) -> None:
    """Compare de-g1 braille_transcribe(use_caps=false) against official liblouis de-g1.ctb.

    :param lou_translate_bin: Path to ``lou_translate``.
    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    :param text: Input German phrase to compare.
    """
    expected = _lou_translate(lou_translate_bin, "de-g1.ctb", text)
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    script = f"""
include <BOSL2/std.scad>
include <de-g1.scad>
include <braille.scad>

echo(braille_transcribe("{escaped}", use_caps=false));
cube(1);
"""
    result = openscad_runner.run_script(script, tmp_path, name="diff_de_g1.scad")
    assert not result.failed, f"OpenSCAD failed: errors={result.errors}\n{result.stderr}"
    assert result.echos, "No ECHO output captured from OpenSCAD"
    actual = json.loads(result.echos[0])
    assert actual == expected
