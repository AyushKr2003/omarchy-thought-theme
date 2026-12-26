#!/usr/bin/env python3
"""Build and check Thought.

  tools/theme.py          check the colours against the rules in README.md
  tools/theme.py build    write shell.toml from Omarchy's own template, then check

Run build after changing colors.toml, or when an Omarchy update changes the
template.
"""
import itertools, math, os, re, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OMARCHY = Path(os.environ.get("OMARCHY_PATH") or "/usr/share/omarchy")
TEMPLATE = OMARCHY / "default/themed/shell.toml.tpl"
PANEL = "#050b15"  # panels are darker than windows, for the glass look
HUES = ["red", "orange", "yellow", "green", "cyan", "blue", "magenta"]
# Machado et al. 2009, full severity, in linear RGB.
CVD = {
    "deuteranopia": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.01182, .04294, .968881)),
    "protanopia": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
}


def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def linear(h):
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb(h)]


def mix(a, b, t):
    return "#" + "".join(f"{round(255 * (x + (y - x) * t)):02x}" for x, y in zip(rgb(a), rgb(b)))


def wcag(a, b):
    lum = sorted((sum(k * c for k, c in zip((.2126, .7152, .0722), linear(h))) for h in (a, b)), reverse=True)
    return (lum[0] + .05) / (lum[1] + .05)


def lc(text, back):
    """APCA 0.1.9 contrast of light text on a dark background, as a positive number."""
    def y(h):
        v = sum(k * c ** 2.4 for k, c in zip((.2126729, .7151522, .072175), rgb(h)))
        return v + (.022 - v) ** 1.414 if v < .022 else v
    return max(0, -((y(back) ** .65 - y(text) ** .62) * 1.14 + .027) * 100)


def oklab(v):
    m = ((.4122214708, .5363325363, .0514459929), (.2119034982, .6806995451, .1073969566), (.0883024619, .2817188376, .6299787005))
    l, a, b = (max(sum(p * q for p, q in zip(r, v)), 0) ** (1 / 3) for r in m)
    return (.2104542553 * l + .793617785 * a - .0040720468 * b, 1.9779984951 * l - 2.428592205 * a + .4505937099 * b,
            .0259040371 * l + .7827717662 * a - .808675766 * b)


def distance(a, b, sight=None):
    def see(h):
        v = linear(h)
        return oklab([min(1, max(0, sum(p * q for p, q in zip(r, v)))) for r in CVD[sight]] if sight else v)
    return math.dist(see(a), see(b)) * 100


def build(c):
    roles = dict(c)
    out = TEMPLATE.read_text()
    out = re.sub(r"\{\{ shell_gradient \w+ (\w+) \}\}", lambda m: roles[m[1]], out)
    out = re.sub(r"\{\{ mix (\w+) (\w+) ([\d.]+)%? \}\}", lambda m: mix(roles[m[1]], roles[m[2]], float(m[3]) / 100), out)
    roles["background"] = PANEL
    out = re.sub(r"\{\{ (\w+) \}\}", lambda m: roles[m[1]], out)
    assert "{{" not in out, "the template has a token this script does not know"
    tomllib.loads(out)
    (ROOT / "shell.toml").write_text(
        "# Written by tools/theme.py from Omarchy's template: change that, not this.\n"
        f"# The panels are darker than the windows ({PANEL}), for the glass look.\n" + out)


def check(c):
    bad = 0

    def rule(name, value, low, high=math.inf):
        nonlocal bad
        ok = low <= value <= high
        bad += not ok
        limit = f"{low:g} to {high:g}" if high < math.inf else f"at least {low:g}"
        print(f"{'ok  ' if ok else 'FAIL'} {name:44} {value:5.1f}  ({limit})")

    bg = c["background"]
    panel = tomllib.loads((ROOT / "shell.toml").read_text())["popups"]["background"]
    m3 = tomllib.loads((ROOT / "omacale.toml").read_text())
    rule("text on a window, Lc", lc(c["foreground"], bg), 75, 90)
    rule("text on a panel, Lc", lc(c["foreground"], panel), 75, 90)
    rule("Omacale text on its surface, Lc", lc(m3["onSurface"], m3["surface"]), 75, 90)
    rule("brightest text on a window, Lc", lc(c["bright_foreground"], bg), 75, 90)
    rule("selected text, Lc", lc(c["foreground"], c["selection"]), 60)
    rule("comments on a window, Lc", lc(c["muted"], bg), 45)
    rule("comments on a window, WCAG", wcag(c["muted"], bg), 4.5)
    rule("dimmest colour on a window, Lc", min(lc(c[h], bg) for h in HUES), 53)
    rule("dimmest colour on a window, WCAG", min(wcag(c[h], bg) for h in HUES), 4.5)
    for h in ("red", "green"):
        rule(f"text on a changed word in a {h} diff, Lc", lc(c["foreground"], mix(bg, c[h], .32)), 55)
    for sight in (None, *CVD):
        d, a, b = min((distance(c[a], c[b], sight), a, b) for a, b in itertools.combinations(HUES, 2))
        rule(f"closest pair, {sight or 'full colour vision'} ({a}, {b})", d, 6 if sight else 9)
    return bad


if __name__ == "__main__":
    colors = tomllib.loads((ROOT / "colors.toml").read_text())
    if sys.argv[1:] == ["build"]:
        build(colors)
    sys.exit(bool(check(colors)))
