#!/usr/bin/env python3
"""Pick a third colour for two quiet ones, or fix a gradient that goes grey.

  accent.py pair '#f4ead5' '#3b2a20'        # background, secondary -> accents
  accent.py gradient '#2563eb' '#facc15'    # is the middle muddy? CSS that fixes it
Accents sit across the OKLCH wheel from the pair, are the most colourful thing on
the page, go bright on dark and deep on light, and reach 3:1 on the background.
"""
import argparse
import sys

import _color as c


def lit(value):
    rgb = c.parse(value)
    if not rgb or rgb[3] < 1:
        raise SystemExit("error: not an opaque literal colour: " + value)
    return rgb


def pair(bg_s, second_s):
    bg, second = lit(bg_s), lit(second_s)
    a, b = c.rgb_to_oklch(bg), c.rgb_to_oklch(second)
    lead = a if a[1] >= b[1] else b
    if lead[1] < .02:
        print("Both colours are neutral, so any hue works. Take it from the product: the paint, fabric, food or light.")
        hues = [("warm", 45), ("cool", 255), ("electric", 330)]
    else:
        hues = [("opposite", (lead[2] + 180) % 360), ("split -30", (lead[2] + 150) % 360), ("split +30", (lead[2] + 210) % 360)]
    dark = a[0] < .5
    quiet = max(a[1], b[1])
    print("Pair: %s background, %s secondary (%s page)" % (c.to_hex(bg), c.to_hex(second), "dark" if dark else "light"))
    if quiet > .16:
        print("Note: the pair is already loud (chroma %.2f). Lower its chroma, or the accent will have to fight it." % quiet)
    for name, h in hues:
        best = None
        for i in range(30, 93):
            rgb = c.oklch_to_rgb(i / 100, .37, h)
            C = c.rgb_to_oklch(rgb)[1]
            if c.contrast(rgb + (1.0,), bg) >= 3 and (best is None or C > best[0]):
                best = (C, rgb, i / 100)
        C, rgb, _ = best
        ink = max(("#ffffff", "#111111"), key=lambda k: c.contrast(c.parse(k), rgb + (1.0,)))
        print("  %-10s %s  %.1f:1 on background, text on it %s (%.1f:1)%s" % (
            name, c.to_hex(rgb), c.contrast(rgb + (1.0,), bg), ink, c.contrast(c.parse(ink), rgb + (1.0,)), "" if C > quiet else "  quieter than the pair"))
    print("Use one, on one thing, at 10% of the area or less.")


def gradient(x, y):
    a, b = lit(x), lit(y)
    A, B = c.rgb_to_oklch(a), c.rgb_to_oklch(b)
    mid = c.rgb_to_oklch(tuple((a[i] + b[i]) / 2 for i in range(3)))
    want = (A[1] + B[1]) / 2
    keep = mid[1] / want if want > .02 else 1
    print("sRGB midpoint keeps %d%% of the colour" % round(100 * min(1, keep)))
    d = (B[2] - A[2] + 180) % 360 - 180
    m = c.lch_hex((A[0] + B[0]) / 2, want, (A[2] + d / 2) % 360)
    if keep < .7:
        print("Muddy. Use:\n  background: linear-gradient(90deg in oklch, %s, %s);" % (c.to_hex(a), c.to_hex(b)))
        print("  /* or, for tools without oklch */ linear-gradient(90deg, %s, %s, %s);" % (c.to_hex(a), m, c.to_hex(b)))
    else:
        print("Fine as it is. Adding `in oklch` is still harmless.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=("pair", "gradient"))
    p.add_argument("a")
    p.add_argument("b")
    a = p.parse_args()
    (pair if a.mode == "pair" else gradient)(a.a, a.b)
    return 0


if __name__ == "__main__":
    sys.exit(main())
