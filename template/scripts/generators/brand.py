"""The repo's brand look: two gradient colours, from an explicit palette, else the app icon, else the kit default.

Pure standard library. Banners, the brand hero and any diagram generator call `resolve()` so they all share one pair.
"""

from __future__ import annotations

import base64
import colorsys
import re
import struct
import zlib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

DEFAULT = ("#22d3ee", "#8b5cf6")  # the kit's cyan and violet
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
SVG_COLOUR = re.compile(r"""(?:fill|stroke|stop-color)\s*[=:]\s*["']?\s*(#[0-9a-fA-F]{3,6})\b""")
MAX_PIXELS = 1_000_000  # a larger PNG is skipped: the pure-python reader would be slow
Source = Literal["palette", "icon", "default"]


class BrandError(Exception):
    """The icon could not be read; the message says why in plain words."""


@dataclass(frozen=True)
class Brand:
    """The two colours and where they came from."""

    start: str
    end: str
    source: Source
    note: str = ""

    @property
    def pair(self) -> tuple[str, str]:
        """The two colours, start then end."""
        return self.start, self.end


def config_values(root: Path) -> dict[str, str]:
    """Return the KEY=value lines of root/.sdd/config.env (no environment overrides)."""
    path = root / ".sdd" / "config.env"
    values: dict[str, str] = {}
    for line in path.read_text().splitlines() if path.exists() else []:
        key, sep, value = line.partition("=")
        if sep and not line.lstrip().startswith("#"):
            values[key.strip()] = value.strip().strip('"')
    return values


def clean_hex(text: str) -> str:
    """Return a valid #rrggbb in lower case, or an empty text when the input is not one."""
    text = text.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{3}", text):
        text = "#" + "".join(c * 2 for c in text[1:])
    return text.lower() if HEX.match(text) else ""


def to_rgb(colour: str) -> tuple[int, int, int]:
    """Turn #rrggbb into (r, g, b)."""
    return int(colour[1:3], 16), int(colour[3:5], 16), int(colour[5:7], 16)


def to_hex(rgb: tuple[int, int, int]) -> str:
    """Turn (r, g, b) into #rrggbb."""
    return "#{:02x}{:02x}{:02x}".format(*rgb)


def svg_colours(text: str) -> Counter[str]:
    """Count the fill, stroke and stop-color hex values of an SVG."""
    found = (clean_hex(m) for m in SVG_COLOUR.findall(text))
    return Counter(c for c in found if c)


def read_png(data: bytes) -> Counter[str]:
    """Count the opaque colours of a non-interlaced 8-bit PNG (grey, RGB, palette, grey+alpha, RGBA)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise BrandError("the icon is not a PNG file")
    chunks, pos = {}, 8
    idat = b""
    while pos + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[pos : pos + 8])
        body = data[pos + 8 : pos + 8 + size]
        if kind == b"IDAT":
            idat += body
        else:
            chunks.setdefault(kind, body)
        pos += size + 12
    width, height, depth, ctype, _, _, interlace = struct.unpack(">IIBBBBB", chunks[b"IHDR"])
    if depth != 8 or interlace or ctype not in (0, 2, 3, 4, 6):
        raise BrandError("this PNG kind (not 8-bit or interlaced) is not read: pass --brand-from and --brand-to")
    if width * height > MAX_PIXELS:
        raise BrandError("the PNG is larger than 1 megapixel: use an SVG, a smaller PNG, or pass --brand-from and --brand-to")
    rows = unfilter(zlib.decompress(idat), width, height, {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype])
    return count_pixels(rows, ctype, chunks.get(b"PLTE", b""), chunks.get(b"tRNS", b""))


def unfilter(raw: bytes, width: int, height: int, bpp: int) -> list[bytearray]:
    """Undo the PNG row filters and return the pixel rows."""
    stride, rows, prev = width * bpp, [], bytearray(width * bpp)
    for y in range(height):
        kind, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], (prev[i - bpp] if i >= bpp else 0)
            line[i] = (line[i] + predict(kind, a, b, c)) & 255
        rows.append(line)
        prev = line
    return rows


def predict(kind: int, a: int, b: int, c: int) -> int:
    """The PNG predictor of one filter type for left a, up b and up-left c."""
    if kind == 1:
        return a
    if kind == 2:
        return b
    if kind == 3:
        return (a + b) // 2
    if kind == 4:
        p = a + b - c
        pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
        return a if pa <= pb and pa <= pc else (b if pb <= pc else c)
    return 0


def count_pixels(rows: list[bytearray], ctype: int, palette: bytes, trans: bytes) -> Counter[str]:
    """Count the opaque pixels of the rows, colours rounded to 16 levels per channel."""
    counts: Counter[str] = Counter()
    for line in rows:
        for pixel in pixels(line, ctype, palette, trans):
            if pixel[3] >= 128:
                counts[to_hex(tuple(min(255, (v // 16) * 16 + 8) for v in pixel[:3]))] += 1  # type: ignore[arg-type]
    return counts


def pixels(line: bytearray, ctype: int, palette: bytes, trans: bytes):
    """Yield (r, g, b, alpha) for every pixel of one row."""
    if ctype == 3:
        for i in line:
            alpha = trans[i] if i < len(trans) else 255
            yield (*palette[i * 3 : i * 3 + 3], alpha)
        return
    step = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    for i in range(0, len(line), step):
        p = line[i : i + step]
        if ctype == 0:
            yield (p[0], p[0], p[0], 255)
        elif ctype == 4:
            yield (p[0], p[0], p[0], p[1])
        else:
            yield (p[0], p[1], p[2], p[3] if ctype == 6 else 255)


def icon_colours(path: Path) -> Counter[str]:
    """Count the colours of an icon file (.svg or .png); a clear BrandError for anything else."""
    if not path.is_file():
        raise BrandError(f"icon not found: {path}")
    if path.suffix.lower() == ".svg":
        return svg_colours(path.read_text(errors="replace"))
    if path.suffix.lower() == ".png":
        return read_png(path.read_bytes())
    raise BrandError("the icon must be an .svg or a .png: pass --brand-from and --brand-to instead")


def vividness(colour: str) -> tuple[float, float, float]:
    """Return (hue 0-360, saturation, value) of a colour."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in to_rgb(colour)))
    return h * 360, s, v


def pick_pair(counts: Counter[str]) -> tuple[str, str] | None:
    """Pick two vivid, different colours from a colour count; None when the icon has no vivid colour.

    Near-white, near-black and grey colours are ignored. Colours group by hue (30 degree steps), the group with the
    most vivid weight wins, and the second colour is the best group at least 45 degrees away (else the first, hue shifted).
    """
    groups: dict[int, Counter[str]] = {}
    score: Counter[int] = Counter()
    for colour, n in counts.items():
        hue, sat, val = vividness(colour)
        if sat < 0.35 or val < 0.35:
            continue
        key = int(hue // 30)
        groups.setdefault(key, Counter())[colour] += n
        score[key] += n * sat * val
    if not score:
        return None
    first_key = score.most_common(1)[0][0]
    first = best_in(groups[first_key])
    far = [k for k in score if hue_gap(k * 30 + 15, first_key * 30 + 15) >= 45]
    if far:
        return first, best_in(groups[max(far, key=lambda k: score[k])])
    return first, shift_hue(first, 45)


def best_in(group: Counter[str]) -> str:
    """The most vivid, then most frequent colour of one hue group."""
    return max(group, key=lambda c: (round(vividness(c)[1] * vividness(c)[2], 2), group[c]))


def hue_gap(a: float, b: float) -> float:
    """The smaller angle between two hues, in degrees."""
    gap = abs(a - b) % 360
    return min(gap, 360 - gap)


def shift_hue(colour: str, degrees: float) -> str:
    """Return the colour with its hue turned by `degrees`."""
    h, s, v = colorsys.rgb_to_hsv(*(c / 255 for c in to_rgb(colour)))
    r, g, b = colorsys.hsv_to_rgb((h + degrees / 360) % 1, s, v)
    return to_hex((round(r * 255), round(g * 255), round(b * 255)))


def resolve(root: Path, brand_from: str = "", brand_to: str = "", icon: str = "") -> Brand:
    """The brand colours: explicit palette (arguments, else config), else picked from the icon, else the kit default.

    An argument beats the config. Only one colour given: the other comes from the icon, else the default.
    """
    cfg = config_values(root)
    start = clean_hex(brand_from or cfg.get("SDD_BRAND_FROM", ""))
    end = clean_hex(brand_to or cfg.get("SDD_BRAND_TO", ""))
    if start and end:
        return Brand(start, end, "palette")
    icon = icon or cfg.get("SDD_BRAND_ICON", "")
    picked, note = None, ""
    if icon:
        try:
            picked = pick_pair(icon_colours(root / icon))
        except (BrandError, zlib.error, struct.error, KeyError) as error:
            note = f"colours not taken from the icon: {error}"
        else:
            note = "" if picked else "the icon has no vivid colour: using the default pair"
    if picked:
        return Brand(start or picked[0], end or picked[1], "icon")
    if start or end:
        return Brand(start or DEFAULT[0], end or DEFAULT[1], "palette", note)
    return Brand(*DEFAULT, "default", note)


def icon_markup(path: Path, x: float, y: float, size: float) -> str:
    """Return the app logo drawn in a square at (x, y): an SVG nested as is, a PNG embedded as a data URI."""
    box = f'x="{x}" y="{y}" width="{size}" height="{size}"'
    if path.suffix.lower() == ".png":
        data = base64.b64encode(path.read_bytes()).decode()
        return f'<image {box} href="data:image/png;base64,{data}"/>'
    text = path.read_text()
    root = re.search(r"<svg\b[^>]*>", text)
    head = root.group(0) if root else ""
    inner = re.sub(r"^.*?<svg\b[^>]*>|</svg>\s*$", "", text.strip(), flags=re.S)
    view = re.search(r'viewBox="([^"]+)"', head)
    return f'<svg {box} viewBox="{view.group(1) if view else "0 0 64 64"}">{inner}</svg>'


def tint(base: str, colour: str, share: float) -> str:
    """Mix `share` of `colour` into `base`, both #rrggbb."""
    mixed = (round(a + (b - a) * share) for a, b in zip(to_rgb(base), to_rgb(colour)))
    return to_hex(tuple(mixed))  # type: ignore[arg-type]


def background(defs: str, brand: Brand) -> str:
    """Give the dark background a touch of the repo's colours; the kit default stays as it is."""
    if brand.source == "default":
        return defs
    return defs.replace("#060b18", tint("#060b18", brand.start, 0.08)).replace("#0d1b36", tint("#0d1b36", brand.end, 0.12))
