#!/usr/bin/env python3
"""The 60/30/10 and blur tests, measured on a screenshot (web or any phone).

  screen_balance.py home.png
  xcrun simctl io booted screenshot home.png ; adb exec-out screencap -p > home.png
Reports background, secondary and accent share, accent hue count, empty space,
left/right balance and the number of tonal zones left after a heavy blur.
Photos and illustrations count as colour, so crop them out or read with care.
PNG only (macOS: sips -s format png in.jpg --out out.png). Exit 1 with --strict if a check fails.
"""
import argparse
import json
import struct
import sys
import zlib
from collections import Counter

import _color as c


def read_png(path):
    with open(path, "rb") as h:
        data = h.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    i, idat, plte, head = 8, [], None, None
    while i < len(data):
        n, kind = struct.unpack(">I4s", data[i:i + 8])
        body = data[i + 8:i + 8 + n]
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"PLTE":
            plte = body
        elif kind == b"IDAT":
            idat.append(body)
        i += n + 12
    w, h, depth, ctype, _, _, lace = head
    if lace or depth not in (8, 16) or (ctype == 3 and depth != 8):
        raise ValueError("unsupported PNG (interlaced or low bit depth); re-export it")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bpp, raw = ch * depth // 8, zlib.decompress(b"".join(idat))
    stride, prev, rows = w * bpp, bytearray(w * bpp), []
    step = max(1, w // 240)  # sample; full resolution adds nothing here
    for y in range(h):
        o = y * (stride + 1)
        ft, line = raw[o], bytearray(raw[o + 1:o + 1 + stride])
        if ft == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif ft == 2:
            line = bytearray((a + b) & 255 for a, b in zip(line, prev))
        elif ft == 3:
            for x in range(stride):
                line[x] = (line[x] + (((line[x - bpp] if x >= bpp else 0) + prev[x]) >> 1)) & 255
        elif ft == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b, d = prev[x], prev[x - bpp] if x >= bpp else 0
                q = a + b - d
                pa, pb, pd = abs(q - a), abs(q - b), abs(q - d)
                line[x] = (line[x] + (a if pa <= pb and pa <= pd else b if pb <= pd else d)) & 255
        prev = line
        if y % step == 0:
            k, row = depth // 8, []
            for x in range(0, w, step):
                p = [line[x * bpp + j * k] for j in range(ch)]
                if ctype == 3:
                    p = list(plte[p[0] * 3:p[0] * 3 + 3])
                elif ch <= 2:
                    p = [p[0]] * 3
                row.append(tuple(p[:3]))
            rows.append(row)
    return rows


def blur_zones(rows, cells=12):
    """Average into large cells, then count tonal groups that cover 4% or more."""
    h, w = len(rows), len(rows[0])
    size = max(1, w // cells)
    seen = Counter()
    for y in range(0, h - size + 1, size):
        for x in range(0, w - size + 1, size):
            px = [rows[yy][xx] for yy in range(y, y + size, 2) for xx in range(x, x + size, 2)]
            L, C, H = c.rgb_to_oklch([sum(p[i] for p in px) / len(px) / 255 for i in range(3)])
            seen[(round(L * 8), round(H / 45) % 8 if C > .06 else -1)] += 1
    n = sum(seen.values()) or 1
    return sum(1 for v in seen.values() if v / n >= .04)


def analyse(rows):
    cache, tone, hues = {}, Counter(), Counter()
    total = accent = left = right = 0
    flat = []
    for row in rows:
        for p in row:
            if p not in cache:
                cache[p] = c.rgb_to_oklch([v / 255 for v in p])
            tone[tuple(v >> 3 for v in p)] += 1
            total += 1
    bgkey = tone.most_common(1)[0][0]
    bg = c.rgb_to_oklch([(v * 8 + 4) / 255 for v in bgkey])
    w = len(rows[0])
    bgn = 0
    for row in rows:
        for x, p in enumerate(row):
            L, C, H = cache[p]
            near_bg = abs(L - bg[0]) < .035 and abs(C - bg[1]) < .03
            bgn += near_bg
            if C > .09 and not near_bg:
                accent += 1
                hues[int(H // 30)] += 1
            weight = abs(L - bg[0]) + C
            if x < w / 2:
                left += weight
            else:
                right += weight
    b = 8
    for y in range(0, len(rows) - b + 1, b):
        for x in range(0, w - b + 1, b):
            ls = [cache[rows[yy][xx]][0] for yy in range(y, y + b) for xx in range(x, x + b)]
            flat.append(max(ls) - min(ls) < .03)
    mass = left + right or 1
    hue_n = sum(1 for v in hues.values() if v / total > .004)
    r = {"background_pct": round(100 * bgn / total, 1), "accent_pct": round(100 * accent / total, 1),
         "accent_hues": hue_n, "empty_pct": round(100 * sum(flat) / max(1, len(flat)), 1),
         "heavier_half_pct": round(100 * max(left, right) / mass, 1), "blur_zones": blur_zones(rows)}
    r["secondary_pct"] = round(100 - r["background_pct"] - r["accent_pct"], 1)
    r["checks"] = [
        ("accent at most 12% of the screen", r["accent_pct"] <= 12),
        ("one or two accent hues (3 allows a status colour)", hue_n <= 3),
        ("dominant background covers 45% or more", r["background_pct"] >= 45),
        ("30% or more of the screen is empty", r["empty_pct"] >= 30),
        ("blur leaves 5 tonal zones or fewer", r["blur_zones"] <= 5),
    ]
    if left + right > total * .02:
        r["checks"].append(("neither half carries over 75% of the weight", r["heavier_half_pct"] <= 75))
    return r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("png", nargs="+")
    p.add_argument("--json", action="store_true")
    p.add_argument("--strict", action="store_true")
    a = p.parse_args()
    fail, out = False, []
    for f in a.png:
        try:
            r = analyse(read_png(f))
        except (ValueError, OSError, struct.error, zlib.error, TypeError) as e:
            print("error: %s: %s" % (f, e), file=sys.stderr)
            return 2
        fail |= not all(ok for _, ok in r["checks"])
        out.append(dict(r, file=f))
        if not a.json:
            print("%s\n  background %s%%, secondary %s%%, accent %s%% (%s hues), empty %s%%, blur zones %s" % (
                f, r["background_pct"], r["secondary_pct"], r["accent_pct"], r["accent_hues"], r["empty_pct"], r["blur_zones"]))
            for name, ok in r["checks"]:
                print("  %s %s" % ("ok  " if ok else "LOOK", name))
    if a.json:
        print(json.dumps(out, indent=2))
    return 1 if fail and a.strict else 0


if __name__ == "__main__":
    sys.exit(main())
