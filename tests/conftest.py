"""Shared pytest fixtures and helpers for brailleSCAD tests."""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import re
import shutil
import subprocess
from typing import Sequence

import pytest


REPO_ROOT: Path = Path(__file__).resolve().parent.parent

WINDOWS_OPENSCAD_CANDIDATES: tuple[Path, ...] = (
    Path(r"C:\Program Files\OpenSCAD\openscad.com"),
    Path(r"C:\Program Files\OpenSCAD\openscad.exe"),
    Path(r"C:\Program Files (x86)\OpenSCAD\openscad.com"),
    Path(r"C:\Program Files (x86)\OpenSCAD\openscad.exe"),
)

WINDOWS_PERL_CANDIDATES: tuple[Path, ...] = (
    Path(r"C:\Program Files\Git\usr\bin\perl.exe"),
    Path(r"C:\Strawberry\perl\bin\perl.exe"),
)

ECHO_PATTERN: re.Pattern[str] = re.compile(r"^\\?ECHO:\s*(.*)$", re.MULTILINE)
ERROR_PATTERN: re.Pattern[str] = re.compile(r"^\\?ERROR:\s*(.*)$", re.MULTILINE)
WARNING_PATTERN: re.Pattern[str] = re.compile(r"^\\?WARNING:\s*(.*)$", re.MULTILINE)


@dataclass(frozen=True)
class OpenSCADResult:
    """Result returned by an OpenSCAD CLI invocation."""

    returncode: int
    stdout: str
    stderr: str
    echos: list[str]
    errors: list[str]
    warnings: list[str]
    output_path: Path

    @property
    def failed(self) -> bool:
        """Return whether OpenSCAD exited non-zero or emitted any ERROR line.

        :return: ``True`` if execution failed or produced an error message.
        """
        return self.returncode != 0 or bool(self.errors)


class OpenSCADRunner:
    """Helper to execute temporary OpenSCAD scripts against the repository."""

    def __init__(self, binary: Path, repo_root: Path) -> None:
        """Initialize the OpenSCAD runner.

        :param binary: Path to the OpenSCAD CLI executable.
        :param repo_root: Root directory of the brailleSCAD repository.
        """
        self._binary: Path = binary
        self._repo_root: Path = repo_root

    def _build_env(self) -> dict[str, str]:
        """Build an environment with OPENSCADPATH including the repo and user libraries.

        :return: Environment dictionary for subprocess execution.
        """
        env = os.environ.copy()
        search_paths: list[str] = [str(self._repo_root)]
        existing = env.get("OPENSCADPATH", "")
        if existing:
            search_paths.append(existing)

        home = Path.home()
        for candidate in (
            home / "Documents" / "OpenSCAD" / "libraries",
            home / ".local" / "share" / "OpenSCAD" / "libraries",
        ):
            if candidate.exists():
                search_paths.append(str(candidate))

        env["OPENSCADPATH"] = os.pathsep.join(search_paths)
        return env

    def run_script(
        self,
        script_content: str,
        tmp_path: Path,
        *,
        name: str = "test_case.scad",
        output_suffix: str = ".csg",
        hardwarnings: bool = True,
        extra_args: Sequence[str] = (),
        timeout_seconds: int = 60,
    ) -> OpenSCADResult:
        """Write and execute an OpenSCAD script, exporting the requested output format.

        :param script_content: OpenSCAD source code to run.
        :param tmp_path: Temporary directory for script and output files.
        :param name: Filename for the temporary script.
        :param output_suffix: Output file suffix (e.g. ``".csg"``, ``".png"``, ``".stl"``).
        :param hardwarnings: Whether to pass ``--hardwarnings`` to OpenSCAD.
        :param extra_args: Additional CLI flags for OpenSCAD.
        :param timeout_seconds: Subprocess timeout in seconds.
        :return: Structured OpenSCAD execution result.
        """
        script_path = tmp_path / name
        output_path = tmp_path / f"{Path(name).stem}{output_suffix}"
        script_path.write_text(script_content, encoding="utf-8")

        cmd: list[str] = [str(self._binary)]
        if hardwarnings:
            cmd.append("--hardwarnings")
        cmd.extend(extra_args)
        cmd.extend(["-o", str(output_path), str(script_path)])

        proc = subprocess.run(
            cmd,
            cwd=self._repo_root,
            env=self._build_env(),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout_seconds,
            check=False,
        )
        combined = f"{proc.stdout}\n{proc.stderr}"
        echos = ECHO_PATTERN.findall(combined)
        errors = ERROR_PATTERN.findall(combined)
        warnings = WARNING_PATTERN.findall(combined)
        return OpenSCADResult(
            returncode=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            echos=echos,
            errors=errors,
            warnings=warnings,
            output_path=output_path,
        )


def _find_binary(env_var: str, names: Sequence[str], fallbacks: Sequence[Path]) -> Path | None:
    """Locate an executable via environment variable, PATH, or fallback paths.

    :param env_var: Optional environment variable overriding discovery.
    :param names: Executable names to look up on PATH.
    :param fallbacks: Platform-specific fallback locations.
    :return: Resolved executable path, or ``None`` if not found.
    """
    override = os.environ.get(env_var)
    if override:
        override_path = Path(override)
        if override_path.exists():
            return override_path

    for name in names:
        found = shutil.which(name)
        if found:
            return Path(found)

    for candidate in fallbacks:
        if candidate.exists():
            return candidate

    return None


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom pytest CLI options.

    :param parser: Pytest argument parser.
    """
    parser.addoption(
        "--export-stl",
        action="store_true",
        default=False,
        help="Also render printable .stl sign files into test_output/ during visual tests.",
    )


@pytest.fixture(scope="session")
def export_stl(request: pytest.FixtureRequest) -> bool:
    """Return whether printable STL export is enabled for visual tests.

    :param request: Pytest fixture request object.
    :return: ``True`` if ``--export-stl`` was passed.
    """
    return bool(request.config.getoption("--export-stl"))


@pytest.fixture(scope="session")
def repo_root() -> Path:
    """Return the brailleSCAD repository root path.

    :return: Repository root directory.
    """
    return REPO_ROOT


@pytest.fixture(scope="session")
def openscad_runner(repo_root: Path) -> OpenSCADRunner:
    """Provide an OpenSCADRunner fixture or skip if OpenSCAD is unavailable.

    :param repo_root: Repository root directory.
    :return: Configured OpenSCADRunner instance.
    """
    binary = _find_binary(
        "OPENSCAD_BIN",
        ("openscad.com", "openscad"),
        WINDOWS_OPENSCAD_CANDIDATES,
    )
    if binary is None:
        pytest.skip("OpenSCAD CLI not found (set OPENSCAD_BIN to override)")
    return OpenSCADRunner(binary=binary, repo_root=repo_root)


@pytest.fixture(scope="session")
def perl_bin() -> Path:
    """Provide the Perl executable path or skip if Perl is unavailable.

    :return: Path to the Perl binary.
    """
    binary = _find_binary("PERL_BIN", ("perl",), WINDOWS_PERL_CANDIDATES)
    if binary is None:
        pytest.skip("Perl executable not found (set PERL_BIN to override)")
    return binary


@pytest.fixture(scope="session")
def lou_translate_bin() -> Path:
    """Provide the liblouis ``lou_translate`` binary or skip if unavailable.

    :return: Path to ``lou_translate``.
    """
    binary = _find_binary("LOU_TRANSLATE_BIN", ("lou_translate",), ())
    if binary is None:
        pytest.skip("liblouis lou_translate CLI not found")
    return binary
