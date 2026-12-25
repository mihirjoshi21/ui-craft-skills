#!/usr/bin/env python3
"""Check a text/background pair against WCAG and suggest the nearest passing colour.

  contrast.py '#9ca3af' '#ffffff'
  contrast.py 'rgb(255 255 255 / .6)' '#0c1424' --kind large
Exit 0 = pass, 1 = fail, 2 = bad input.
"""
import argparse
import sys

import _color as c

NEED = {"text": 4.5, "large": 3.0, "ui": 3.0, "aaa": 7.0}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("foreground")
    p.add_argument("background")
    p.add_argument("--kind", choices=NEED, default="text",
                   help="text 4.5 | large (24px, or 18.66px bold) 3 | ui (icons, input borders) 3 | aaa 7")
    a = p.parse_args()
    fg, bg = c.parse(a.foreground), c.parse(a.background)
    if not fg or not bg or bg[3] < 1:
        print("error: need two literal colours, and an opaque background", file=sys.stderr)
        return 2
    ratio, need = c.contrast(fg, bg), NEED[a.kind]
    ok = ratio >= need
    print("%s %.2f:1 (needs %.1f:1 for %s)" % ("PASS" if ok else "FAIL", ratio, need, a.kind))
    if not ok:
        print("nearest passing foreground: %s" % (c.nearest_passing(fg, bg, need) or "none on this background"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
