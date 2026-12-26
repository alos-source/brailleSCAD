"""OpenSCAD functional, regression, and geometry tests for braille.scad."""

from __future__ import annotations

from pathlib import Path

import pytest

from conftest import OpenSCADRunner


def _assert_scad_ok(result, context: str = "") -> None:
    """Assert that an OpenSCAD run succeeded cleanly without errors or warnings.

    :param result: OpenSCADResult returned by OpenSCADRunner.
    :param context: Optional label for failure diagnostics.
    """
    assert not result.failed and not result.warnings, (
        f"OpenSCAD failed ({context}) with exit code {result.returncode}, "
        f"errors={result.errors}, warnings={result.warnings}.\n"
        f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )


def test_grade2_transcription_assertions(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Verify Grade 2 transcription rules, contractions, numbers, and regressions.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <en-us-g2.scad>
include <braille.scad>

// Documented example
assert(
    braille_transcribe("This is a test.") == [6, 1456, 0, 24, 234, 0, 1, 0, 2345, 15, 34, 256],
    "Basic sentence transcription mismatch"
);

// Empty string
assert(braille_transcribe("") == [], "Empty string should transcribe to empty list");

// Regression: joinword followed by digit (previously failed with undefined isLitdigit)
assert(braille_transcribe("to 5") == [235, 3456, 15], "joinword + digit mismatch");
assert(braille_transcribe("to the") == [235, 2346], "joinword + word mismatch");

// Regression: syllable opcode (previously returned undef)
assert(braille_transcribe("hound") == [125, 135, 136, 1345, 145], "syllable 'hound' mismatch");
assert(
    braille_transcribe("greyhound") == [1245, 1235, 15, 13456, 125, 135, 136, 1345, 145],
    "syllable 'greyhound' mismatch"
);

// Regression: prepunc / postpunc via _br_punctuation_scan
assert(braille_transcribe("(test)") == [2356, 2345, 15, 34, 2356], "parentheses punctuation mismatch");

// Numbers, decimals, and letter sign after numbers
assert(
    braille_transcribe("The value 44 is smaller than 132.") ==
    [6, 2346, 0, 1236, 1, 123, 136, 15, 0, 3456, 145, 145, 0, 24, 234, 0, 234, 134, 1, 123, 123, 12456, 0, 1456, 1, 1345, 0, 3456, 1, 14, 12, 256],
    "Numbers sentence mismatch"
);
assert(braille_transcribe("3.4") == [3456, 14, 46, 145], "Decimal number mismatch");
assert(braille_transcribe("1aaa") == [3456, 1, 56, 1, 1, 1], "Number followed by lowercase needs letter sign");

// Capitalization modes (single cap, all-caps word, mid-word end of caps)
assert(
    braille_transcribe("Look look LOOK LOOk") ==
    [6, 123, 135, 135, 13, 0, 123, 135, 135, 13, 0, 6, 6, 123, 135, 135, 13, 0, 6, 6, 123, 135, 135, 6, 3, 13],
    "Capitalization transitions mismatch"
);

// largesign removes space between consecutive largesign words
assert(braille_transcribe("and the") == [12346, 2346], "largesign space removal mismatch");
assert(braille_transcribe("for the") == [123456, 2346], "largesign 'for the' mismatch");

// repeated opcode
assert(braille_transcribe("----") == [36], "repeated dash mismatch");

cube(1);
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_g2.scad")
    _assert_scad_ok(result, "grade2 transcription")


def test_grade1_transcription_and_render(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Verify Grade 1 transcription (uncontracted) and braille() method support.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <en-us-g1.scad>
include <braille.scad>

// In Grade 1, 'This' is spelled out letter by letter (no 'th' contraction 1456)
assert(
    braille_transcribe("This") == [6, 2345, 125, 24, 234],
    "Grade 1 should not apply Grade 2 contractions"
);
assert(braille_transcribe("to 5") == [2345, 135, 0, 3456, 15], "Grade 1 'to 5' mismatch");

braille("Hello 123", method="en-us-g1", $fn=12);
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_g1.scad")
    _assert_scad_ok(result, "grade1 transcription and render")
    assert result.output_path.exists()
    assert result.output_path.stat().st_size > 0


def test_braille_unicode_conversion(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Verify Unicode braille conversion including spaces and blank cells.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <en-us-g2.scad>
include <braille.scad>

assert(
    braille_unicode("⠿⠺⠱ ⠞⠉⠀⠇") == [123456, 2456, 156, 0, 2345, 14, 0, 123],
    "Documented unicode conversion mismatch"
);
assert(braille_unicode(" ") == [0], "ASCII space should map to [0]");
assert(braille_unicode("⠀") == [0], "Unicode braille blank U+2800 should map to [0]");
assert(braille_unicode("⠁") == [1], "Dot 1 mismatch");
assert(braille_unicode("⠿") == [123456], "All 6 dots mismatch");

cube(1);
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_unicode.scad")
    _assert_scad_ok(result, "unicode conversion")


def test_geometry_styles_sizes_methods_and_chaining(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Smoke-test all braille() styles, sizes, methods, and BOSL2 attachment chaining.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <en-us-g2.scad>
include <braille.scad>

$fn = 12;

// All styles and sizes
braille("Hi", method="en-us-g2", style="sphere", size="small");
fwd(15) braille("Hi", method="en-us-g2", style="cone", size="large");
fwd(30) braille("Hi", method="en-us-g2", style="cyl", size="small");

// Unicode and dots methods (including numeric, string, empty, and zero cells)
fwd(45) braille("⠿⠺⠱ ⠞⠉⠀⠇", method="unicode");
fwd(60) braille(["245", "145", "", 0, "0", 134, 346], method="dots");

// BOSL2 attachment and row chaining
right(80)
cuboid([50, 14, 30]) {
    attach(FRONT)
        braille("Top", anchor=BOTTOM + BACK)
        position(FWD) braille("Bottom", style="cone", anchor=BACK);
}
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_geom.scad")
    _assert_scad_ok(result, "geometry smoke test")
    assert result.output_path.exists()
    assert result.output_path.stat().st_size > 0


@pytest.mark.parametrize(
    ("case_name", "call_expr"),
    [
        ("invalid_method", 'braille("hi", method="unknown");'),
        ("invalid_style", 'braille("hi", style="pyramid");'),
        ("invalid_size", 'braille("hi", size="huge");'),
        ("dots_non_list", 'braille("123", method="dots");'),
        ("dots_invalid_digit", 'braille([127], method="dots");'),
        ("unicode_non_braille", 'echo(braille_unicode("A"));'),
        ("unsupported_char", 'echo(braille_transcribe("☺"));'),
    ],
)
def test_invalid_inputs_raise_assertion(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
    case_name: str,
    call_expr: str,
) -> None:
    """Verify invalid arguments trigger OpenSCAD assertions and non-zero exit codes.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    :param case_name: Identifier for the negative test case.
    :param call_expr: OpenSCAD statement expected to fail.
    """
    script = f"""
include <BOSL2/std.scad>
include <en-us-g2.scad>
include <braille.scad>

{call_expr}
"""
    result = openscad_runner.run_script(script, tmp_path, name=f"neg_{case_name}.scad")
    assert result.failed and any("Assertion" in err for err in result.errors), (
        f"Expected OpenSCAD assertion failure for {case_name}, "
        f"got returncode={result.returncode}, errors={result.errors}.\n"
        f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
    )
