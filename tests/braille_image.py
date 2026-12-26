"""Optical Braille dot decoder for top-down orthographic OpenSCAD PNG exports.

Extracts raised Braille dots from a high-contrast top-down PNG image, maps them
back onto the 2x3 Braille cell grid, and returns both brailleSCAD dot numbers
(e.g. ``[46, 2345, 1256, 1235, 15]``) and Unicode Braille (e.g. ``⠨⠞⠳⠗⠑``).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import logging
import math
from pathlib import Path
import sys

from PIL import Image


LOGGER = logging.getLogger(__name__)

# Ratios from braille.scad (_braille_cell_sep / _braille_dot_sep)
CELL_TO_DOT_RATIOS: dict[str, float] = {
    "small": 0.254 / 0.092,
    "large": 0.27 / 0.095,
    "marburg": 6.0 / 2.5,
}

DEFAULT_DARK_THRESHOLD: int = 128
MIN_BLOB_PIXELS: int = 4
GRID_TOLERANCE_RATIO: float = 0.32


@dataclass(frozen=True)
class DecodedBrailleImage:
    """Result of optically decoding a top-down Braille PNG."""

    dots: list[int]
    unicode_braille: str
    blob_count: int
    dot_sep_px: float


def dots_to_unicode(dot_list: list[int]) -> str:
    """Convert a list of brailleSCAD dot numbers into a Unicode Braille string.

    :param dot_list: List of dot-number integers (0 for empty cell).
    :return: Unicode Braille string using code points U+2800..U+283F.
    """
    chars: list[str] = []
    for cell in dot_list:
        if cell == 0:
            chars.append("\u2800")
            continue
        mask = 0
        for ch in str(cell):
            bit = int(ch) - 1
            if not 0 <= bit <= 5:
                raise ValueError(f"Invalid braille dot digit {ch!r} in cell {cell}")
            mask |= 1 << bit
        chars.append(chr(0x2800 + mask))
    return "".join(chars)


def _find_dark_blob_centroids(
    image: Image.Image,
    threshold: int = DEFAULT_DARK_THRESHOLD,
    min_pixels: int = MIN_BLOB_PIXELS,
) -> list[tuple[float, float]]:
    """Find (x, y) centroids of all dark connected components in a grayscale image.

    :param image: PIL Image to inspect.
    :param threshold: Grayscale luminance below which a pixel is considered a dot.
    :param min_pixels: Minimum pixel count for a valid dot blob.
    :return: List of ``(cx, cy)`` centroid coordinates in pixels.
    """
    gray = image.convert("L")
    width, height = gray.size
    pixels = gray.load()
    visited = bytearray(width * height)
    centroids: list[tuple[float, float]] = []

    for y in range(height):
        row_offset = y * width
        for x in range(width):
            idx = row_offset + x
            if visited[idx] or pixels[x, y] >= threshold:
                continue

            queue: deque[tuple[int, int]] = deque([(x, y)])
            visited[idx] = 1
            sum_x = 0.0
            sum_y = 0.0
            count = 0

            while queue:
                cx, cy = queue.popleft()
                sum_x += cx
                sum_y += cy
                count += 1

                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < width and 0 <= ny < height:
                        nidx = ny * width + nx
                        if not visited[nidx] and pixels[nx, ny] < threshold:
                            visited[nidx] = 1
                            queue.append((nx, ny))

            if count >= min_pixels:
                centroids.append((sum_x / count, sum_y / count))

    return centroids


def _estimate_dot_sep_px(centroids: list[tuple[float, float]]) -> float:
    """Estimate the inter-dot spacing in pixels from nearest-neighbor blob distances.

    :param centroids: Detected dot centroids.
    :return: Estimated dot separation in pixels.
    """
    if len(centroids) < 2:
        raise ValueError("At least 2 dots are required to estimate Braille grid spacing")

    nearest_dists: list[float] = []
    for i, (x1, y1) in enumerate(centroids):
        best = math.inf
        for j, (x2, y2) in enumerate(centroids):
            if i == j:
                continue
            dist = math.hypot(x2 - x1, y2 - y1)
            if dist < best:
                best = dist
        nearest_dists.append(best)

    min_dist = min(nearest_dists)
    # Average all nearest-neighbor distances close to the fundamental 1*dot_sep spacing
    unit_dists = [d for d in nearest_dists if d <= min_dist * 1.15]
    return sum(unit_dists) / len(unit_dists)


def decode_braille_png(
    image_path: Path,
    *,
    cell_count: int,
    size: str = "small",
    threshold: int = DEFAULT_DARK_THRESHOLD,
) -> DecodedBrailleImage:
    """Decode a centered top-down orthographic OpenSCAD PNG of ``braille()``.

    Assumes ``braille()`` is centered at the origin ``(0, 0)`` and rendered with
    dark dots on a light background using orthographic top-down projection
    (``--projection=o --camera=0,0,0,0,0,0,<dist>``).

    :param image_path: Path to the rendered PNG image.
    :param cell_count: Number of Braille cells in the rendered line.
    :param size: Braille size preset used during rendering (``"small"`` or ``"large"``).
    :param threshold: Luminance threshold separating dark dots from background.
    :return: Decoded dot numbers, Unicode Braille string, and diagnostic metrics.
    """
    if size not in CELL_TO_DOT_RATIOS:
        raise ValueError(
            f"size must be one of {sorted(CELL_TO_DOT_RATIOS)}, got {size!r}"
        )
    if cell_count <= 0:
        raise ValueError(f"cell_count must be positive, got {cell_count}")

    with Image.open(image_path) as img:
        width, height = img.size
        centroids = _find_dark_blob_centroids(img, threshold=threshold)

    if not centroids:
        return DecodedBrailleImage(
            dots=[0] * cell_count,
            unicode_braille=dots_to_unicode([0] * cell_count),
            blob_count=0,
            dot_sep_px=0.0,
        )

    dot_sep_px = _estimate_dot_sep_px(centroids)
    cell_sep_px = dot_sep_px * CELL_TO_DOT_RATIOS[size]

    center_x = width / 2.0
    center_y = height / 2.0
    # Matches braille.scad layout:
    # - Row 0 (dots 1,4) is at y = center_y - dot_sep_px (top in image coords)
    # - Row 1 (dots 2,5) is at y = center_y
    # - Row 2 (dots 3,6) is at y = center_y + dot_sep_px (bottom in image coords)
    # - Cell i left col is at center_x - dot_sep_px/2 - (cell_count-1)*cell_sep_px/2 + i*cell_sep_px
    x0 = center_x - dot_sep_px / 2.0 - (cell_count - 1) * cell_sep_px / 2.0
    y0 = center_y - dot_sep_px

    tolerance = dot_sep_px * GRID_TOLERANCE_RATIO
    cells: list[set[int]] = [set() for _ in range(cell_count)]

    for cx, cy in centroids:
        row_f = (cy - y0) / dot_sep_px
        row = round(row_f)
        if not 0 <= row <= 2 or abs(cy - (y0 + row * dot_sep_px)) > tolerance:
            raise ValueError(
                f"Dot at ({cx:.1f}, {cy:.1f}) does not align with Braille rows "
                f"(row_f={row_f:.2f}, dot_sep_px={dot_sep_px:.2f})"
            )

        # Match against the nearest (cell_idx, col) position
        best_match: tuple[int, int] | None = None
        best_dx = math.inf
        for cell_idx in range(cell_count):
            for col in (0, 1):
                expected_x = x0 + cell_idx * cell_sep_px + col * dot_sep_px
                dx = abs(cx - expected_x)
                if dx < best_dx:
                    best_dx = dx
                    best_match = (cell_idx, col)

        if best_match is None or best_dx > tolerance:
            raise ValueError(
                f"Dot at ({cx:.1f}, {cy:.1f}) does not align with any Braille column "
                f"(best_dx={best_dx:.2f}, tolerance={tolerance:.2f})"
            )

        cell_idx, col = best_match
        dot_number = col * 3 + row + 1
        cells[cell_idx].add(dot_number)

    decoded_dots: list[int] = [
        0 if not cell_dots else int("".join(str(d) for d in sorted(cell_dots)))
        for cell_dots in cells
    ]
    return DecodedBrailleImage(
        dots=decoded_dots,
        unicode_braille=dots_to_unicode(decoded_dots),
        blob_count=len(centroids),
        dot_sep_px=dot_sep_px,
    )


def main(argv: list[str]) -> int:
    """CLI entrypoint to decode a top-down Braille PNG from the command line.

    :param argv: Command-line arguments (``<png_path> <cell_count> [small|large]``).
    :return: Process exit code.
    """
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if len(argv) < 3:
        LOGGER.error("Usage: python braille_image.py <png_path> <cell_count> [small|large|marburg]")
        return 2

    image_path = Path(argv[1])
    cell_count = int(argv[2])
    size = argv[3] if len(argv) > 3 else "small"

    decoded = decode_braille_png(image_path, cell_count=cell_count, size=size)
    LOGGER.info("Dots:    %s", decoded.dots)
    LOGGER.info("Unicode: %s", decoded.unicode_braille)
    LOGGER.info("Blobs:   %d (dot_sep=%.2f px)", decoded.blob_count, decoded.dot_sep_px)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
