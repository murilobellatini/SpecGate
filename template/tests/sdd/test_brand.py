"""Tests of the brand look: colour picking, config reading, the hero generator and its --check. No network."""

import struct
import sys
import zlib
from collections import Counter
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "scripts" / "generators"))
sys.path.insert(0, str(root / "scripts" / "setup"))
sys.path.insert(0, str(root / "scripts" / "lib"))
import brand  # noqa: E402
import make_brand_hero  # noqa: E402
import onboard  # noqa: E402

SVG = '<svg viewBox="0 0 64 64"><rect fill="#ff7b9a" width="40" height="40"/><circle fill="#39f2e0" r="9"/><path fill="#ffffff" stroke="#111"/></svg>'


def png(pixels: list[list[tuple[int, int, int, int]]]) -> bytes:
    """Return a tiny RGBA PNG (filter 0) of the given rows."""
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in pixels)

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    head = struct.pack(">IIBBBBB", len(pixels[0]), len(pixels), 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def repo(tmp_path: Path, config: str = "") -> Path:
    """Make a repo folder with a config.env and a VERSION."""
    (tmp_path / ".sdd").mkdir()
    (tmp_path / ".sdd" / "config.env").write_text(config)
    (tmp_path / "VERSION").write_text("1.2.3\n")
    return tmp_path


def test_svg_colours_are_read() -> None:
    """Fill and stroke hex values are counted, short hex expanded."""
    counts = brand.svg_colours('<g fill="#f00" stroke="#00ff00"/>')
    assert counts == Counter({"#ff0000": 1, "#00ff00": 1})


def test_vivid_colours_win_over_grey_white_black() -> None:
    """Grey, white and black never become the brand."""
    counts = Counter({"#ffffff": 900, "#111111": 500, "#808080": 300, "#ff7b9a": 10, "#39f2e0": 8})
    assert set(brand.pick_pair(counts)) == {"#ff7b9a", "#39f2e0"}


def test_one_hue_gives_a_shifted_second_colour() -> None:
    """An icon with one vivid hue still gets two different colours."""
    first, second = brand.pick_pair(Counter({"#ff0000": 5}))
    assert first == "#ff0000" and second != first


def test_no_vivid_colour_is_none() -> None:
    """A grey icon gives nothing to pick."""
    assert brand.pick_pair(Counter({"#888888": 5, "#ffffff": 5})) is None


def test_png_colours_are_read() -> None:
    """The stdlib PNG reader counts opaque pixels and skips transparent ones."""
    red, blue, clear = (230, 20, 30, 255), (30, 60, 240, 255), (0, 255, 0, 0)
    counts = brand.read_png(png([[red, red], [blue, clear]]))
    assert sum(counts.values()) == 3
    assert brand.pick_pair(counts) is not None


def test_bad_png_gives_a_clear_message() -> None:
    """A file that is not a PNG raises BrandError."""
    with pytest.raises(brand.BrandError):
        brand.read_png(b"nope")


def test_palette_beats_icon(tmp_path: Path) -> None:
    """Explicit colours in config win over the icon."""
    base = repo(tmp_path, 'SDD_BRAND_FROM="#112233"\nSDD_BRAND_TO="#445566"\nSDD_BRAND_ICON="icon.svg"\n')
    (base / "icon.svg").write_text(SVG)
    found = brand.resolve(base)
    assert (found.pair, found.source) == (("#112233", "#445566"), "palette")


def test_argument_beats_config(tmp_path: Path) -> None:
    """A flag colour wins over the config one."""
    base = repo(tmp_path, 'SDD_BRAND_FROM="#112233"\nSDD_BRAND_TO="#445566"\n')
    assert brand.resolve(base, brand_from="#abcdef").pair == ("#abcdef", "#445566")


def test_icon_is_used_without_palette(tmp_path: Path) -> None:
    """No palette: colours come from the icon (svg and png)."""
    base = repo(tmp_path, 'SDD_BRAND_FROM=""\nSDD_BRAND_ICON="icon.svg"\n')
    (base / "icon.svg").write_text(SVG)
    assert brand.resolve(base).source == "icon"
    (base / "icon.png").write_bytes(png([[(230, 20, 30, 255)] * 3, [(30, 60, 240, 255)] * 3]))
    assert brand.resolve(base, icon="icon.png").source == "icon"


def test_default_pair_without_anything(tmp_path: Path) -> None:
    """No palette and no icon: the kit pair; a missing icon adds a note."""
    base = repo(tmp_path, 'SDD_BRAND_ICON="missing.png"\n')
    found = brand.resolve(base)
    assert found.pair == brand.DEFAULT and found.source == "default" and "not found" in found.note


def test_config_values_ignore_comments(tmp_path: Path) -> None:
    """Config lines are read, quotes removed, comments skipped."""
    base = repo(tmp_path, '# SDD_APP_NAME=no\nSDD_APP_NAME="Fit Go"\n')
    assert brand.config_values(base) == {"SDD_APP_NAME": "Fit Go"}


def test_hero_is_written_and_checked(tmp_path: Path, monkeypatch, capsys) -> None:
    """The hero carries the name, tagline, chips, version and brand colour; --check passes, then fails when stale."""
    base = repo(tmp_path, 'SDD_APP_NAME="Fit Go"\nSDD_TAGLINE="Timer"\nSDD_BRAND_CHIPS="Offline|Free"\nSDD_BRAND_ICON="icon.svg"\n')
    (base / "icon.svg").write_text(SVG)
    monkeypatch.setattr(make_brand_hero, "ROOT", base)
    monkeypatch.setattr(make_brand_hero, "OUT", base / "docs" / "assets" / "banners" / "brand-hero.svg")
    assert make_brand_hero.main(["--check"]) == 1
    assert make_brand_hero.main([]) == 0
    text = make_brand_hero.OUT.read_text()
    assert all(w in text for w in ("Fit Go", "Timer", "Offline", "Free", "v1.2.3", "#ff7b9a"))
    assert make_brand_hero.main(["--check"]) == 0
    (base / "VERSION").write_text("1.2.4\n")
    assert make_brand_hero.main(["--check"]) == 1
    capsys.readouterr()


def test_hero_does_nothing_when_not_configured(tmp_path: Path) -> None:
    """No app name and no icon: nothing to build."""
    assert make_brand_hero.build(repo(tmp_path)) is None


def test_onboard_flags_save_the_look(tmp_path: Path) -> None:
    """Flags are saved, colours picked from the icon fill the palette, and a second run changes nothing."""
    base = repo(tmp_path, "SDD_OWNER=me\n")
    (base / "icon.svg").write_text(SVG)
    argv = ["--icon", "icon.svg", "--app-name", "Fit Go", "--tagline", "Timer"]
    onboard.setup_brand(argv, root=base, interactive=False)
    text = (base / ".sdd" / "config.env").read_text()
    assert 'SDD_BRAND_ICON="icon.svg"' in text and 'SDD_APP_NAME="Fit Go"' in text and 'SDD_BRAND_FROM="#' in text
    onboard.setup_brand(argv, root=base, interactive=False)
    assert (base / ".sdd" / "config.env").read_text().count("\nSDD_APP_NAME=") == 1


def test_onboard_without_terminal_or_flags_changes_nothing(tmp_path: Path) -> None:
    """Non-interactive and no flags: config stays as it was."""
    base = repo(tmp_path, "SDD_OWNER=me\n")
    assert onboard.setup_brand([], root=base, interactive=False) == {}
    assert (base / ".sdd" / "config.env").read_text() == "SDD_OWNER=me\n"


def test_onboard_asks_when_interactive(tmp_path: Path) -> None:
    """Answering yes asks for icon, palette, name and tagline."""
    base = repo(tmp_path, "SDD_OWNER=me\n")
    answers = iter(["y", "", "#112233", "#445566", "Fit Go", ""])
    saved = onboard.setup_brand([], root=base, interactive=True, ask=lambda _: next(answers))
    assert saved["SDD_BRAND_FROM"] == "#112233" and saved["SDD_APP_NAME"] == "Fit Go"


def test_onboard_no_answer_saves_nothing(tmp_path: Path) -> None:
    """Answering no leaves the config alone."""
    base = repo(tmp_path, "SDD_OWNER=me\n")
    assert onboard.setup_brand([], root=base, interactive=True, ask=lambda _: "n") == {}


def test_onboard_bad_hex_stops(tmp_path: Path) -> None:
    """A colour that is not hex stops with a message."""
    with pytest.raises(SystemExit):
        onboard.setup_brand(["--brand-from", "red"], root=repo(tmp_path, "SDD_OWNER=me\n"), interactive=False)


def test_banner_shows_own_logo_and_tinted_background(tmp_path: Path, monkeypatch) -> None:
    """With an icon set, a banner draws the logo in its own colours and tints the dark background."""
    import make_banners

    root_dir = repo(tmp_path, "SDD_BRAND_ICON=logo.svg\n")
    (root_dir / "logo.svg").write_text(SVG)
    monkeypatch.setattr(make_banners, "ROOT", root_dir)
    out = make_banners.banner_svg({"id": "a", "icon": "check", "title": "A", "subtitle": "b"}, "1.0.0")
    assert "#39f2e0" in out and "#0d1b36" not in out and "M128 24l86 50" not in out
