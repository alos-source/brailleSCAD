"""Tests for the liblouis2OpenSCAD.pl Perl table converter."""

from __future__ import annotations

from pathlib import Path
import subprocess

from conftest import OpenSCADRunner


def _run_perl(perl_bin: Path, args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    """Execute Perl with the given arguments.

    :param perl_bin: Path to the Perl executable.
    :param args: Arguments passed to Perl.
    :param cwd: Working directory for execution.
    :return: Completed subprocess result.
    """
    return subprocess.run(
        [str(perl_bin), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
        check=False,
    )


def test_perl_syntax_check(perl_bin: Path, repo_root: Path) -> None:
    """Verify liblouis2OpenSCAD.pl passes Perl syntax checking.

    :param perl_bin: Path to the Perl executable.
    :param repo_root: Repository root directory.
    """
    converter = repo_root / "liblouis2OpenSCAD.pl"
    proc = _run_perl(perl_bin, ["-c", str(converter)], cwd=repo_root)
    assert proc.returncode == 0, f"Perl syntax check failed:\n{proc.stderr}"


def test_convert_opcodes_comments_and_syllable(
    perl_bin: Path,
    openscad_runner: OpenSCADRunner,
    repo_root: Path,
    tmp_path: Path,
) -> None:
    """Verify opcode parsing, comment stripping, syllable dots, and OpenSCAD validity.

    :param perl_bin: Path to the Perl executable.
    :param openscad_runner: OpenSCAD CLI runner fixture.
    :param repo_root: Repository root directory.
    :param tmp_path: Temporary directory for fixture files.
    """
    fixture_ctb = tmp_path / "mini.ctb"
    fixture_ctb.write_text(
        "\n".join(
            [
                "# Sample liblouis table",
                "space \\s 0 # space",
                "lowercase a 1",
                "lowercase h 125",
                "base uppercase A a",
                "litdigit 1 1",
                'punctuation " 2356',
                "letsign 56 # letter sign comment",
                "numsign 3456 # number sign",
                "capsletter 6",
                "begcapsword 6-6",
                "endcapsword 6-3",
                "comp6 a 1 # should be ignored",
                "nofor always x 1346 # should be ignored",
                "noback always th 1456 # noback stripped",
                "syllable hound 125-1256-1345-145 # syllable with dots",
                "syllable away = # syllable literal",
                "word the 2346",
                "",
            ]
        ),
        encoding="utf-8",
    )

    converter = repo_root / "liblouis2OpenSCAD.pl"
    proc = _run_perl(perl_bin, [str(converter), str(fixture_ctb)], cwd=repo_root)
    assert proc.returncode == 0, f"Converter failed:\n{proc.stderr}"

    generated = proc.stdout
    assert '_br_lowercase = "ah";' in generated
    assert '_br_uppercase = "A";' in generated
    assert '_br_litdigit = "1";' in generated
    assert 'braille_case_table = [["A"], ["a"]];' in generated
    assert '["letsign", [56]]' in generated
    assert '["syllable", "hound", [125,1256,1345,145]]' in generated
    assert '["syllable", "away", "="]' in generated
    assert '["always", "th", [1456]]' in generated
    assert '["word", "the", [2346]]' in generated
    assert "comp6" not in generated
    assert "nofor" not in generated

    # Confirm the generated .scad table parses cleanly with OpenSCAD
    generated_path = tmp_path / "mini.scad"
    generated_path.write_text(generated, encoding="utf-8")
    check_script = f'include <{generated_path.as_posix()}>\ncube(1);\n'
    scad_result = openscad_runner.run_script(check_script, tmp_path, name="check_mini.scad")
    assert scad_result.returncode == 0, (
        f"Generated SCAD failed OpenSCAD parse:\n{scad_result.stderr}"
    )


def test_convert_recursive_include(
    perl_bin: Path,
    repo_root: Path,
    tmp_path: Path,
) -> None:
    """Verify recursive ``include`` directives resolve relative to the table directory.

    :param perl_bin: Path to the Perl executable.
    :param repo_root: Repository root directory.
    :param tmp_path: Temporary directory for fixture files.
    """
    included = tmp_path / "included.uti"
    included.write_text("lowercase b 12\n", encoding="utf-8")

    main_ctb = tmp_path / "main.ctb"
    main_ctb.write_text("include included.uti\nlowercase a 1\n", encoding="utf-8")

    converter = repo_root / "liblouis2OpenSCAD.pl"
    proc = _run_perl(perl_bin, [converter.as_posix(), main_ctb.as_posix()], cwd=repo_root)
    assert proc.returncode == 0, f"Converter failed on include:\n{proc.stderr}"
    assert '_br_lowercase = "ba";' in proc.stdout


def test_convert_unknown_opcode_fails(
    perl_bin: Path,
    repo_root: Path,
    tmp_path: Path,
) -> None:
    """Verify an unrecognized liblouis opcode terminates the converter with an error.

    :param perl_bin: Path to the Perl executable.
    :param repo_root: Repository root directory.
    :param tmp_path: Temporary directory for fixture files.
    """
    bad_ctb = tmp_path / "bad.ctb"
    bad_ctb.write_text("notanopcode foo bar\n", encoding="utf-8")

    converter = repo_root / "liblouis2OpenSCAD.pl"
    proc = _run_perl(perl_bin, [str(converter), str(bad_ctb)], cwd=repo_root)
    assert proc.returncode != 0
