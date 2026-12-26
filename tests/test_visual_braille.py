"""Visual end-to-end tests that render OpenSCAD PNGs and optically decode the Braille dots."""

from __future__ import annotations

from pathlib import Path

import pytest

from braille_image import decode_braille_png, dots_to_unicode
from conftest import OpenSCADRunner


@pytest.mark.parametrize(
    ("case_name", "table_file", "method", "text", "expected_dots", "size", "use_caps"),
    [
        (
            "de_g1_tuere_default_nocaps",
            "de-g1.scad",
            "de-g1",
            "Türe",
            [2345, 1256, 1235, 15],
            "small",
            None,
        ),
        (
            "de_g1_tuere_with_caps",
            "de-g1.scad",
            "de-g1",
            "Türe",
            [46, 2345, 1256, 1235, 15],
            "small",
            True,
        ),
        (
            "de_g1_hallo_welt",
            "de-g1.scad",
            "de-g1",
            "Hallo Welt!",
            [125, 1, 123, 123, 135, 0, 2456, 15, 123, 2345, 235],
            "small",
            None,
        ),
        (
            "en_us_g2_test",
            "en-us-g2.scad",
            "en-us-g2",
            "This is a test.",
            [6, 1456, 0, 24, 234, 0, 1, 0, 2345, 15, 34, 256],
            "small",
            None,
        ),
        (
            "de_g1_large_schule",
            "de-g1.scad",
            "de-g1",
            "Schule",
            [156, 136, 123, 15],
            "large",
            None,
        ),
    ],
)
def test_rendered_png_decodes_to_expected_braille(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
    case_name: str,
    table_file: str,
    method: str,
    text: str,
    expected_dots: list[int],
    size: str,
    use_caps: bool | None,
) -> None:
    """Render a top-down orthographic PNG and optically verify every Braille dot position.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for script and PNG output.
    :param case_name: Identifier for the visual test case.
    :param table_file: Braille table file to include.
    :param method: Braille method argument.
    :param text: Input text to render.
    :param expected_dots: Expected list of brailleSCAD dot numbers.
    :param size: Braille size preset (``"small"`` or ``"large"``).
    :param use_caps: Optional explicit ``use_caps`` override (``None`` tests default).
    """
    escaped = text.replace("\\", "\\\\").replace('"', '\\"')
    caps_arg = "" if use_caps is None else f", use_caps={'true' if use_caps else 'false'}"
    script = f"""
include <BOSL2/std.scad>
include <{table_file}>
include <braille.scad>

$fn = 20;
color("black")
    braille("{escaped}", method="{method}", size="{size}", style="cyl"{caps_arg});
"""
    # Orthographic top-down view centered at (0, 0, 0), wide enough for up to ~16 cells
    distance = max(120, len(expected_dots) * 18)
    result = openscad_runner.run_script(
        script,
        tmp_path,
        name=f"{case_name}.scad",
        output_suffix=".png",
        extra_args=(
            "--projection=o",
            f"--camera=0,0,0,0,0,0,{distance}",
            "--imgsize=1600,320",
        ),
    )
    assert not result.failed and not result.warnings, (
        f"PNG render failed for {case_name}: returncode={result.returncode}, "
        f"errors={result.errors}, warnings={result.warnings}\n{result.stdout}\n{result.stderr}"
    )
    assert result.output_path.exists() and result.output_path.stat().st_size > 0

    decoded = decode_braille_png(result.output_path, cell_count=len(expected_dots), size=size)
    assert decoded.dots == expected_dots, (
        f"Visual PNG decode mismatch for {text!r}:\n"
        f"  expected: {expected_dots} ({dots_to_unicode(expected_dots)})\n"
        f"  decoded:  {decoded.dots} ({decoded.unicode_braille})"
    )
    assert decoded.unicode_braille == dots_to_unicode(expected_dots)
