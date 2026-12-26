"""Data-driven visual tests that render OpenSCAD PNGs and optically decode Braille dots.

Test cases are loaded from ``tests/visual_cases.json``, grouped by language/method.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import math
from pathlib import Path
import shutil

import pytest

from braille_image import decode_braille_png, dots_to_unicode
from conftest import OpenSCADRunner


CASES_FILE: Path = Path(__file__).resolve().parent / "visual_cases.json"
CELL_SEP_MM_SMALL: float = 0.254 * 25.4
CELL_SEP_MM_LARGE: float = 0.27 * 25.4


@dataclass(frozen=True)
class VisualCase:
    """Single visual Braille test case loaded from ``visual_cases.json``."""

    method: str
    table_file: str
    name: str
    text: str
    expected_dots: list[int] | None
    size: str
    use_caps: bool | None

    @property
    def test_id(self) -> str:
        """Return a readable pytest ID for this case.

        :return: Combined ``<method>:<name>`` identifier.
        """
        return f"{self.method}:{self.name}"


def _load_visual_cases(cases_file: Path = CASES_FILE) -> list[VisualCase]:
    """Load all visual test cases from the JSON specification file.

    :param cases_file: Path to ``visual_cases.json``.
    :return: Flat list of ``VisualCase`` entries across all configured languages.
    """
    raw = json.loads(cases_file.read_text(encoding="utf-8"))
    loaded: list[VisualCase] = []
    for method, group in raw.items():
        table_file = str(group["table"])
        for entry in group["cases"]:
            loaded.append(
                VisualCase(
                    method=method,
                    table_file=table_file,
                    name=str(entry["name"]),
                    text=str(entry["text"]),
                    expected_dots=entry.get("expected_dots"),
                    size=str(entry.get("size", "small")),
                    use_caps=entry.get("use_caps"),
                )
            )
    return loaded


VISUAL_CASES: list[VisualCase] = _load_visual_cases()


def _transcribe_dots(
    openscad_runner: OpenSCADRunner,
    tmp_path: Path,
    case: VisualCase,
    escaped_text: str,
) -> list[int]:
    """Compute the dot list via ``braille_transcribe()`` when ``expected_dots`` is omitted.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param tmp_path: Temporary directory for helper script.
    :param case: Visual test case metadata.
    :param escaped_text: OpenSCAD-escaped input text.
    :return: Transcribed list of dot numbers.
    """
    eff_use_caps = (case.method != "de-g1") if case.use_caps is None else case.use_caps
    caps_flag = "true" if eff_use_caps else "false"
    script = f"""
include <BOSL2/std.scad>
include <{case.table_file}>
include <braille.scad>

echo(braille_transcribe("{escaped_text}", use_caps={caps_flag}));
cube(1);
"""
    result = openscad_runner.run_script(script, tmp_path, name=f"{case.name}_dots.scad")
    assert not result.failed and result.echos, (
        f"Failed to transcribe {case.test_id}: errors={result.errors}\n{result.stderr}"
    )
    return json.loads(result.echos[0])


@pytest.mark.parametrize("case", VISUAL_CASES, ids=[c.test_id for c in VISUAL_CASES])
def test_rendered_png_decodes_to_expected_braille(
    openscad_runner: OpenSCADRunner,
    repo_root: Path,
    export_stl: bool,
    tmp_path: Path,
    case: VisualCase,
) -> None:
    """Render a top-down orthographic PNG and optically verify every Braille dot position.

    Saves the rendered PNG into ``test_output/<method>/<name>.png``. When ``--export-stl``
    is passed, also renders a printable sign plaque into ``test_output/<method>/<name>.stl``.

    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param repo_root: Repository root directory.
    :param export_stl: Whether to also export a printable STL sign.
    :param tmp_path: Temporary directory for script and intermediate output.
    :param case: Visual test case loaded from ``tests/visual_cases.json``.
    """
    escaped = case.text.replace("\\", "\\\\").replace('"', '\\"')
    expected_dots = (
        case.expected_dots
        if case.expected_dots is not None
        else _transcribe_dots(openscad_runner, tmp_path, case, escaped)
    )
    caps_arg = "" if case.use_caps is None else f", use_caps={'true' if case.use_caps else 'false'}"
    script = f"""
include <BOSL2/std.scad>
include <{case.table_file}>
include <braille.scad>

$fn = 20;
color("black")
    braille("{escaped}", method="{case.method}", size="{case.size}", style="cyl"{caps_arg});
"""
    distance = max(120, len(expected_dots) * 10)
    result = openscad_runner.run_script(
        script,
        tmp_path,
        name=f"{case.name}.scad",
        output_suffix=".png",
        extra_args=(
            "--projection=o",
            f"--camera=0,0,0,0,0,0,{distance}",
            "--imgsize=1600,320",
        ),
    )
    assert not result.failed and not result.warnings, (
        f"PNG render failed for {case.test_id}: returncode={result.returncode}, "
        f"errors={result.errors}, warnings={result.warnings}\n{result.stdout}\n{result.stderr}"
    )
    assert result.output_path.exists() and result.output_path.stat().st_size > 0

    output_dir = repo_root / "test_output" / case.method
    output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(result.output_path, output_dir / f"{case.name}.png")

    decoded = decode_braille_png(result.output_path, cell_count=len(expected_dots), size=case.size)
    assert decoded.dots == expected_dots, (
        f"Visual PNG decode mismatch for {case.test_id} ({case.text!r}):\n"
        f"  expected: {expected_dots} ({dots_to_unicode(expected_dots)})\n"
        f"  decoded:  {decoded.dots} ({decoded.unicode_braille})"
    )
    assert decoded.unicode_braille == dots_to_unicode(expected_dots)

    if export_stl:
        cell_sep_mm = CELL_SEP_MM_SMALL if case.size == "small" else CELL_SEP_MM_LARGE
        plate_width = max(40, math.ceil(len(expected_dots) * cell_sep_mm + 16))
        plate_height = 22
        plate_thickness = 2.4
        corner_radius = 2.5
        notch_radius = 2.5
        notch_y = plate_height / 2 - corner_radius - notch_radius - 1.0
        stl_script = f"""
include <BOSL2/std.scad>
include <{case.table_file}>
include <braille.scad>

$fn = 16;
linear_extrude(height={plate_thickness})
    difference() {{
        rect([{plate_width}, {plate_height}], rounding={corner_radius});
        // Tactile orientation notch (Lesekerbe) on the upper-left edge
        translate([-{plate_width} / 2, {notch_y}])
            circle(r={notch_radius});
    }}
up({plate_thickness})
    braille("{escaped}", method="{case.method}", size="{case.size}", style="sphere"{caps_arg}, anchor=BOTTOM);
"""
        stl_result = openscad_runner.run_script(
            stl_script,
            tmp_path,
            name=f"{case.name}_sign.scad",
            output_suffix=".stl",
            timeout_seconds=180,
        )
        assert not stl_result.failed and not stl_result.warnings, (
            f"STL render failed for {case.test_id}: returncode={stl_result.returncode}, "
            f"errors={stl_result.errors}, warnings={stl_result.warnings}\n"
            f"{stl_result.stdout}\n{stl_result.stderr}"
        )
        assert stl_result.output_path.exists() and stl_result.output_path.stat().st_size > 0
        shutil.copy2(stl_result.output_path, output_dir / f"{case.name}.stl")
