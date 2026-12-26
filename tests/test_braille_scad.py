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

// Regression: syllable opcode (previously returned undef or lost dot pattern)
assert(braille_transcribe("hound") == [125, 46, 145], "syllable 'hound' mismatch");
assert(
    braille_transcribe("greyhound") == [1245, 1235, 15, 13456, 125, 46, 145],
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


def test_german_vollschrift_de_g1(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Verify German Grade 1 (Deutsche Vollschrift) Lautgruppen, umlauts, caps, and render.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <de-g1.scad>
include <braille.scad>

// All 8 official Vollschrift Lautgruppen: sch, au, eu, ei, ch, st, äu, ie
assert(braille_transcribe("sch") == [156], "de-g1 'sch' mismatch");
assert(braille_transcribe("au") == [16], "de-g1 'au' mismatch");
assert(braille_transcribe("eu") == [126], "de-g1 'eu' mismatch");
assert(braille_transcribe("ei") == [146], "de-g1 'ei' mismatch");
assert(braille_transcribe("ch") == [1456], "de-g1 'ch' mismatch");
assert(braille_transcribe("st") == [23456], "de-g1 'st' mismatch");
assert(braille_transcribe("äu") == [34], "de-g1 'äu' mismatch");
assert(braille_transcribe("ie") == [346], "de-g1 'ie' mismatch");

// Priority: 'sch' (3 chars) must match before 'ch' (2 chars), also when capitalized
assert(braille_transcribe("schule") == [156, 136, 123, 15], "de-g1 'schule' mismatch");
assert(braille_transcribe("Schule") == [46, 156, 136, 123, 15], "de-g1 'Schule' mismatch");

// Umlauts, sharp s, and uppercase umlauts (via _br_downcase / braille_case_table)
assert(braille_transcribe("äöüß") == [345, 246, 1256, 2346], "de-g1 umlauts mismatch");
assert(braille_transcribe("Türe") == [46, 2345, 1256, 1235, 15], "de-g1 'Türe' mismatch");
assert(braille_transcribe("Äpfel") == [46, 345, 1234, 124, 15, 123], "de-g1 uppercase Ä mismatch");
assert(braille_transcribe("Äußerst") == [46, 34, 2346, 15, 1235, 23456], "de-g1 'Äußerst' mismatch");
assert(braille_transcribe("Öl") == [46, 246, 123], "de-g1 uppercase Ö mismatch");
assert(braille_transcribe("Übung") == [46, 1256, 12, 136, 1345, 1245], "de-g1 uppercase Ü mismatch");
assert(braille_transcribe("ÜBER") == [45, 1256, 12, 15, 1235], "de-g1 all-caps with Ü mismatch");

// German punctuation, quotes, and decimal comma
assert(
    braille_transcribe("Hallo Welt!") == [46, 125, 1, 123, 123, 135, 0, 46, 2456, 15, 123, 2345, 235],
    "de-g1 'Hallo Welt!' mismatch"
);
assert(braille_transcribe("\\"Haus\\"") == [236, 46, 125, 16, 234, 356], "de-g1 quotes mismatch");
assert(braille_transcribe("3,5") == [3456, 14, 2, 15], "de-g1 decimal comma mismatch");
assert(braille_transcribe("(test)") == [2356, 2345, 15, 23456, 2356], "de-g1 parens + 'st' mismatch");
assert(braille_transcribe("Haus.") == [46, 125, 16, 234, 3], "de-g1 'Haus.' mismatch");

// Without capitalization markers (use_caps=false, standard for short German signs)
assert(
    braille_transcribe("Hallo Welt!", use_caps=false) ==
    [125, 1, 123, 123, 135, 0, 2456, 15, 123, 2345, 235],
    "de-g1 'Hallo Welt!' without caps mismatch"
);
assert(braille_transcribe("Türe", use_caps=false) == [2345, 1256, 1235, 15], "de-g1 'Türe' without caps mismatch");
assert(braille_transcribe("Schule", use_caps=false) == [156, 136, 123, 15], "de-g1 'Schule' without caps mismatch");
assert(braille_transcribe("Äußerst", use_caps=false) == [34, 2346, 15, 1235, 23456], "de-g1 'Äußerst' without caps mismatch");

braille("Hallo Welt!", method="de-g1", $fn=12);
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_de_g1.scad")
    _assert_scad_ok(result, "german vollschrift de-g1")
    assert result.output_path.exists()
    assert result.output_path.stat().st_size > 0


def test_dot_height_wrap_and_metrics(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
) -> None:
    """Verify dot_height override, braille_wrap(), braille_metrics(), and multi-line braille().

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for test artifacts.
    """
    script = """
include <BOSL2/std.scad>
include <de-g1.scad>
include <braille.scad>

// Word wrapping respects max braille cells per line
assert(
    braille_wrap("Öffnungszeiten Mo-Fr 8-18 Uhr", max_chars=16, use_caps=false) ==
    ["Öffnungszeiten", "Mo-Fr 8-18 Uhr"],
    "braille_wrap word wrap mismatch"
);

// Explicit newlines preserved even without max_chars
assert(braille_wrap("Zeile 1\\nZeile 2") == ["Zeile 1", "Zeile 2"], "explicit newline split mismatch");

// Single long word exceeding max_chars stays intact on one line
assert(braille_wrap("Öffnungszeiten", max_chars=5, use_caps=false) == ["Öffnungszeiten"], "long word wrap mismatch");

// braille_metrics() returns [width_mm, height_mm, dot_height_mm, line_count]
m1 = braille_metrics("Türe", method="de-g1", dot_height=0.6);
assert(abs(m1[2] - 0.6) < 1e-6, "custom dot_height not reflected in metrics");
assert(m1[3] == 1, "single-line count mismatch");

m2 = braille_metrics("Öffnungszeiten Mo-Fr 8-18 Uhr", method="de-g1", max_chars=16, line_spacing=10.0, dot_height=0.6);
assert(m2[3] == 2, "wrapped line count mismatch");
assert(abs(m2[1] - (10.0 + 0.4 * INCH)) < 1e-4, "multi-line height mismatch");

// Marburg Medium (DIN 32976) preset: 6.0mm cell sep, 10.0mm line sep, 0.6mm height
m3 = braille_metrics("Türe", method="de-g1", size="marburg");
assert(abs(m3[0] - 4 * 6.0) < 1e-4, "marburg width mismatch");
assert(abs(m3[1] - 10.0) < 1e-4, "marburg line height mismatch");
assert(abs(m3[2] - 0.6) < 1e-4, "marburg dot height mismatch");

// Multi-line render with custom dot_height and cone/sphere styles
braille("Öffnungszeiten Mo-Fr 8-18 Uhr", method="de-g1", max_chars=16, line_spacing=10.0, dot_height=0.6, style="sphere", $fn=12);
fwd(30) braille("Test", method="de-g1", size="marburg", style="cone", $fn=12);
"""
    result = openscad_runner.run_script(script, tmp_path, name="test_wrap_metrics.scad")
    _assert_scad_ok(result, "dot_height, wrap, and metrics")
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
    "example_name",
    [
        "hello_world_sign.scad",
        "hallo_welt_schild.scad",
        "chained_rows.scad",
        "unicode_and_dots.scad",
    ],
)
def test_example_files_compile_cleanly(
    openscad_runner: OpenSCADRunner,
    repo_root: Path,
    tmp_path: Path,
    example_name: str,
) -> None:
    """Verify every shipped example in ``examples/`` compiles without errors or warnings.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param repo_root: Repository root directory.
    :param tmp_path: Temporary directory for CSG output.
    :param example_name: Filename inside ``examples/``.
    """
    example_path = repo_root / "examples" / example_name
    assert example_path.exists(), f"Missing example file: {example_path}"
    script = f'include <{example_path.as_posix()}>\n'
    result = openscad_runner.run_script(script, tmp_path, name=f"run_{example_name}")
    _assert_scad_ok(result, f"example {example_name}")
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
