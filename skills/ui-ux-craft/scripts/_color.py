"""Colour maths with no dependencies: sRGB, WCAG contrast, OKLCH.

This file is duplicated in skills/art-direction/scripts so each skill can be
copied on its own. tests/test_all.py fails if the copies drift apart.
"""
import math
import re

NAMED = {"black": "#000000", "white": "#ffffff", "red": "#ff0000", "gray": "#808080", "grey": "#808080"}


def parse(value):
    """Return (r, g, b, a) with every channel in 0..1, or None if not a literal colour."""
    s = value.strip().lower()
    s = NAMED.get(s, s)
    m = re.fullmatch(r"#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", s)
    if m:
        h = m.group(1)
        if len(h) <= 4:
            h = "".join(c * 2 for c in h)
        n = [int(h[i:i + 2], 16) / 255 for i in range(0, len(h), 2)]
        return (n[0], n[1], n[2], n[3] if len(n) == 4 else 1.0)
    m = re.fullmatch(r"(rgba?|oklch|hsla?)\(([^()]*)\)", s)
    if not m:
        return None
    parts = [p for p in re.split(r"[\s,/]+", m.group(2).strip()) if p]
    if len(parts) not in (3, 4):
        return None

    def num(p, scale=1.0):
        return float(p[:-1]) / 100 if p.endswith("%") else float(re.sub(r"deg$", "", p)) / scale

    try:
        a = num(parts[3]) if len(parts) == 4 else 1.0
        if m.group(1).startswith("rgb"):
            r, g, b = (num(p, 255) for p in parts[:3])
        elif m.group(1) == "oklch":
            chroma = num(parts[1]) * (0.4 if parts[1].endswith("%") else 1)
            r, g, b = oklch_to_rgb(num(parts[0]), chroma, num(parts[2]))
        else:
            h, sat, li = num(parts[0]) % 360, num(parts[1]), num(parts[2])
            k = lambda n: (n + h / 30) % 12
            f = lambda n: li - sat * min(li, 1 - li) * max(-1, min(k(n) - 3, 9 - k(n), 1))
            r, g, b = f(0), f(8), f(4)
    except ValueError:
        return None
    return tuple(min(1.0, max(0.0, c)) for c in (r, g, b, a))


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def luminance(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def over(fg, bg):
    """Composite a translucent colour on an opaque one."""
    a = fg[3] if len(fg) > 3 else 1.0
    return tuple(fg[i] * a + bg[i] * (1 - a) for i in range(3)) + (1.0,)


def contrast(fg, bg):
    fg = over(fg, bg)
    a, b = luminance(fg), luminance(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def rgb_to_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb[:3])
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return (L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360)


def _raw(L, C, H):
    A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklch_to_rgb(L, C, H):
    """Convert, reducing chroma until the colour fits sRGB."""
    L = min(1.0, max(0.0, L))
    if not all(-1e-4 <= c <= 1.0001 for c in _raw(L, C, H)):
        lo, hi = 0.0, C
        for _ in range(24):
            mid = (lo + hi) / 2
            if all(-1e-4 <= c <= 1.0001 for c in _raw(L, mid, H)):
                lo = mid
            else:
                hi = mid
        C = lo
    return tuple(_gam(min(1.0, max(0.0, c))) for c in _raw(L, C, H))


def to_hex(rgb):
    return "#" + "".join("%02x" % round(min(1, max(0, c)) * 255) for c in rgb[:3])


def lch_hex(L, C, H):
    return to_hex(oklch_to_rgb(L, C, H))


def nearest_passing(fg, bg, target):
    """Closest lightness of the same hue that reaches `target` on bg, or None."""
    L, C, H = rgb_to_oklch(over(fg, bg))
    best = None
    for i in range(0, 1001):
        cand = parse(lch_hex(i / 1000, C, H))
        if contrast(cand, bg) >= target and (best is None or abs(i / 1000 - L) < best[0]):
            best = (abs(i / 1000 - L), to_hex(cand))
    return best and best[1]
