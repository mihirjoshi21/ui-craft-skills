#!/usr/bin/env python3
"""Deterministic UI lint for web, React Native, Flutter, SwiftUI and Jetpack Compose.

  ui_lint.py src/                      # human output
  ui_lint.py lib/ --json               # machine output
  ui_lint.py . --only a11y,form        # rule groups
  ui_lint.py . --max-warnings 0        # strict, for CI
  ui_lint.py --list-rules

error = broken for some users; warn = strong convention; info = taste, judge it.
Suppress with a comment on the same or previous line: ui-lint-ignore [rule-id ...]
Exit 0 = clean, 1 = errors (or too many warnings), 2 = bad usage. No dependencies.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

import _color as color

R = {  # id: (severity, message, fix)
    "a11y/focus-removed": ("error", "Focus outline removed with no :focus-visible replacement", "Add :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }"),
    "a11y/zoom-blocked": ("error", "Viewport blocks pinch zoom", "Remove maximum-scale / user-scalable=no"),
    "a11y/icon-button-name": ("error", "Icon-only button has no accessible name", "Add aria-label / tooltip / contentDescription / accessibilityLabel"),
    "a11y/img-alt": ("error", "Image has no alt attribute", 'Add alt text, or alt="" if decorative'),
    "a11y/click-non-button": ("warn", "Click handler on a non-interactive element", "Use <button>, or add role, tabIndex and key handling"),
    "a11y/contrast": ("error", "Text contrast below WCAG AA", "Run contrast.py for the nearest passing colour"),
    "a11y/tap-target": ("warn", "Tap target below 44px", "Pad the hit area to 44 (48 on Android); the icon can stay small"),
    "a11y/reduced-motion": ("warn", "Animations but no reduced-motion handling in the scanned files", "Honour prefers-reduced-motion / disableAnimations / accessibilityReduceMotion"),
    "form/input-zoom": ("error", "Input text under 16px makes iOS Safari zoom on focus", "Use 16px or more on touch layouts"),
    "form/number-for-code": ("error", "type=number on a code, card, phone or postcode", 'Use type="text" inputmode="numeric" with the right autocomplete'),
    "form/paste-blocked": ("error", "Paste is blocked", "Allow paste; password managers and OTP codes rely on it"),
    "form/placeholder-label": ("warn", "Placeholder is the only label", "Add a visible label; keep the placeholder as an example"),
    "form/autocomplete": ("warn", "Identity field without autocomplete", "Set autocomplete=email, current-password, new-password or one-time-code"),
    "form/keyboard-type": ("warn", "Email, phone or code field without a matching keyboard", "Set the keyboard type"),
    "motion/transition-all": ("warn", "transition: all animates properties you did not choose", "List properties, ideally transform and opacity"),
    "motion/layout-property": ("warn", "Animates a layout property", "Animate transform or opacity"),
    "motion/too-slow": ("warn", "UI transition over 500ms", "150-300ms for most UI, about 350ms for an expanding card"),
    "motion/ease-in": ("warn", "ease-in makes the response feel delayed", "ease-out to enter or leave, ease-in-out to move"),
    "motion/scale-zero": ("warn", "Entrance starts from scale 0", "Start at 0.95 with opacity 0"),
    "motion/press-depth": ("info", "Press scale outside 0.95-0.98", "Buttons sink to 0.95-0.97"),
    "motion/hover-scale": ("info", "Hover grows more than 5%", "About 1.02 is enough"),
    "motion/hover-only": ("warn", "Content revealed only on hover", "Wrap in @media (hover: hover) and add a touch path"),
    "color/pure-black": ("info", "Pure black surface leaves no room for depth", "Use a near-black such as #0c1424"),
    "color/heavy-shadow": ("warn", "Heavy pure-black shadow looks muddy", "Two layers, tinted, around 8-10% opacity"),
    "color/generic-gradient": ("info", "Purple-to-blue or purple-to-pink gradient, a common AI default", "Use one flat accent from the product's own world"),
    "color/grey-sprawl": ("warn", "Too many hard-coded greys", "Keep 9-11 steps and merge near-twins"),
    "type/size-sprawl": ("warn", "Too many distinct font sizes", "Four or five from one ratio (1.25)"),
    "type/near-miss": ("warn", "Two font sizes under 10% apart read as a mistake", "Make them equal or clearly different"),
    "type/weight-sprawl": ("info", "More than three font weights", "Two do the job: 400 and 600"),
    "type/justified": ("warn", "Justified body text opens rivers of space", "Left-align"),
    "space/off-grid": ("info", "Many spacing values are off the 4px grid", "Snap to 4 8 12 16 24 32 48"),
    "layout/100vh": ("warn", "100vh is taller than the visible area on mobile browsers", "Use 100dvh or 100svh"),
    "layout/z-index": ("info", "Magic z-index", "Use a small named scale"),
    "layout/img-size": ("warn", "Image with no reserved size causes layout shift", "Set width and height, or aspect-ratio"),
    "copy/vague-label": ("warn", "Vague button label", "Verb plus object: Create workspace"),
    "copy/vague-error": ("warn", "Error does not say what happened or how to fix it", "Name the cause and offer the next step"),
    "copy/are-you-sure": ("warn", "Generic confirmation", "Name the action: Delete project / Keep project, or offer undo"),
    "slop/stacked-tells": ("warn", "Several generic-AI tells in one file", "One alone is fine; remove most of these"),
    "state/async-no-error": ("error", "Async view has no error state", "Say what failed and offer retry"),
    "state/async-no-loading": ("warn", "Async view has no loading state", "Skeleton in the shape of the content"),
    "state/image-no-fallback": ("warn", "Network image has no error fallback", "Initials, icon or placeholder"),
}

WEB = {".css", ".scss", ".less", ".html", ".htm", ".jsx", ".tsx", ".js", ".ts", ".vue", ".svelte", ".astro"}
MARKUP = WEB - {".css", ".scss", ".less"}
NATIVE = {".dart": "flutter", ".swift": "swiftui", ".kt": "compose"}
SKIP = {"node_modules", ".git", "build", "dist", ".next", ".dart_tool", "Pods", "DerivedData", "coverage", "vendor", ".venv", ".gradle"}
SKIP_FILE = re.compile(r"(\.min\.(js|css)|\.g\.dart|\.freezed\.dart|\.d\.ts|[._](test|spec|stories)\.\w+|_test\.dart)$")
NUMERIC_NAME = r"(otp|passcode|pin|zip|postal|postcode|card-?number|cardnumber|cvc|cvv|phone|tel|verification)"
SMALL_NUM = r"(?:[0-9]|[1-3][0-9]|4[0-3])(?:\.\d+)?"


class File:
    def __init__(self, path, text):
        self.path, self.text, self.hits = path, text, []
        self.ext = os.path.splitext(path)[1].lower()
        self.lines = text.split("\n")
        self.sizes, self.greys, self.weights, self.spaces = Counter(), Counter(), Counter(), Counter()
        self.animates = self.reduced = False

    def add(self, rule, pos, detail=""):
        line = self.text.count("\n", 0, pos) + 1
        near = self.lines[max(0, line - 2):line]
        for s in near:
            m = re.search(r"ui-lint-ignore([^\n*]*)", s)
            if m:
                ids = re.findall(r"[a-z0-9]+/[a-z0-9-]+", m.group(1))
                if not ids or rule in ids:
                    return
        self.hits.append((line, rule, detail))


def blank(m):
    return re.sub(r"[^\n]", " ", m.group(0))


def css_rules(css, base=0):
    """Yield (context list, selector, [(prop, value, pos)]) for every block."""
    css = re.sub(r"/\*.*?\*/", blank, css, flags=re.S)
    css = re.sub(r"(?m)(?<!:)//[^\n]*", blank, css)
    stack, decls, start, depth, i = [], [[]], 0, 0, 0
    while i < len(css):
        ch = css[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in "{};":
            chunk = css[start:i]
            if ch == "{":
                stack.append(" ".join(chunk.split()))
                decls.append([])
            else:
                m = re.match(r"\s*([\w-]+)\s*:\s*(.+)", chunk, re.S)
                if m:
                    decls[-1].append((m.group(1).lower(), m.group(2).strip(), base + start + m.start(1)))
                if ch == "}" and stack:
                    yield stack[:-1], stack[-1], decls.pop()
                    stack.pop()
            start = i + 1
        i += 1


def px(value):
    m = re.fullmatch(r"(-?[\d.]+)(px|rem|em)", value.strip())
    return None if not m else float(m.group(1)) * (1 if m.group(2) == "px" else 16)


def times(value):
    return [float(n) * (1 if u == "ms" else 1000) for n, u in re.findall(r"(?<![\w.-])(\d*\.?\d+)(ms|s)\b", value)]


def is_grey(rgb):
    return rgb[3] == 1 and max(rgb[:3]) - min(rgb[:3]) < 0.06 and 0.04 < rgb[0] < 0.985


def resolve(value, variables, depth=0):
    m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,\s*(.+))?\)", value.strip(), re.S)
    if m and depth < 6:
        nxt = variables.get(m.group(1), m.group(2))
        return resolve(nxt, variables, depth + 1) if nxt else None
    return color.parse(value)


def check_css(f, css, base, variables):
    rules = list(css_rules(css, base))
    has_focus = re.search(r":focus(-visible|-within)?[^{]*\{[^}]*(outline\s*:(?!\s*(none|0))|box-shadow|border)", css)
    for ctx, sel, decls in rules:
        d = {p: (v, pos) for p, v, pos in decls}
        where, at = sel.lower(), " ".join(ctx).lower()
        if "prefers-reduced-motion" in at:
            f.reduced = True
        in_frames = "@keyframes" in at
        for p, v, pos in decls:
            low = v.lower()
            if p == "outline" and re.match(r"(none|0)\b", low) and not has_focus:
                f.add("a11y/focus-removed", pos)
            if p in ("transition", "transition-property", "animation", "animation-duration", "transition-duration"):
                f.animates = True
                if p.startswith("transition") and re.search(r"(^|[\s,])all\b", low):
                    f.add("motion/transition-all", pos)
                if p.startswith("transition") and re.search(r"(^|,)\s*(width|height|top|left|right|bottom|margin|padding|max-height)\b", low):
                    f.add("motion/layout-property", pos, low[:50])
                if p.startswith("transition"):
                    first = [t[0] for t in (times(part) for part in re.split(r",(?![^(]*\))", low)) if t]
                    if first and max(first) > 500:
                        f.add("motion/too-slow", pos, "%dms" % max(first))
                if re.search(r"(?<![\w-])ease-in(?!-)", low):
                    f.add("motion/ease-in", pos)
            if p in ("transform", "scale"):
                m = re.search(r"scale(?:3d)?\(\s*([\d.]+)", low) or (re.match(r"([\d.]+)", low) if p == "scale" else None)
                n = float(m.group(1)) if m else None
                if n is not None:
                    if in_frames and n == 0:
                        f.add("motion/scale-zero", pos)
                    if ":active" in where and (n < .95 or n > .98) and n != 1:
                        f.add("motion/press-depth", pos, "scale %g" % n)
                    if ":hover" in where and n > 1.05:
                        f.add("motion/hover-scale", pos, "scale %g" % n)
            if ":hover" in where and "hover" not in at and ((p == "opacity" and low == "1") or (p == "visibility" and low == "visible") or (p == "display" and low != "none")):
                if ":focus" not in where and re.search(r"opacity\s*:\s*0(?![.\d])|visibility\s*:\s*hidden|display\s*:\s*none", css):
                    f.add("motion/hover-only", pos, sel[:50])
            if p in ("background", "background-color") and resolve(v, variables) == (0, 0, 0, 1) and re.search(r"body|html|:root|dark|page|app", where):
                f.add("color/pure-black", pos)
            if p == "box-shadow":
                for m in re.finditer(r"(rgba?\([^)]*\)|#[0-9a-f]{3,8}\b|\bblack\b)", low):
                    c = color.parse(m.group(1))
                    if c and max(c[:3]) == 0 and c[3] >= .2 and not re.search(r"0 0 0 \d", low):
                        f.add("color/heavy-shadow", pos, "%d%% black" % round(c[3] * 100))
                        break
            if "gradient(" in low:
                hues = [color.rgb_to_oklch(c) for c in map(color.parse, re.findall(r"#[0-9a-f]{3,8}\b|(?:rgba?|oklch|hsla?)\([^()]*\)", low)) if c]
                hues = [h for h in hues if h[1] > .1]
                if any(285 <= h[2] <= 315 for h in hues) and any(250 <= h[2] < 285 or 315 < h[2] <= 360 for h in hues):
                    f.add("color/generic-gradient", pos)
            if p == "font-size" and px(v):
                f.sizes[px(v)] += 1
                if px(v) < 16 and re.search(r"(^|[\s,>])(input|textarea|select)\b", where) and not re.search(r"checkbox|radio|range|min-width|pointer:\s*fine", where + at):
                    f.add("form/input-zoom", pos, v)
            if p == "font-weight" and re.fullmatch(r"\d+", v):
                f.weights[int(v)] += 1
            if p == "text-align" and low.startswith("justify"):
                f.add("type/justified", pos)
            if re.match(r"(padding|margin|gap|row-gap|column-gap)", p):
                for part in v.split():
                    if part.endswith(("px", "rem")) and px(part):
                        f.spaces[abs(px(part))] += 1
            if p in ("height", "min-height") and re.search(r"\b100vh\b", low) and not any(q in ("height", "min-height") and re.search(r"100[ds]vh", w) for q, w, _ in decls):
                f.add("layout/100vh", pos)
            if p == "z-index" and re.fullmatch(r"\d+", v) and int(v) > 100:
                f.add("layout/z-index", pos, v)
            if p in ("width", "height", "min-width", "min-height") and px(v) and px(v) < 24 and re.search(r"(^|[\s,])(button|\.btn[\w-]*|\.icon-button)$", where):
                f.add("a11y/tap-target", pos, v)
            c = color.parse(v)
            if c and is_grey(c) and not p.startswith("--"):
                f.greys[color.to_hex(c)] += 1
        bgv = d.get("background-color") or d.get("background")
        if "color" in d and bgv and not re.search(r"disabled|::selection", where):
            fg, bg = resolve(d["color"][0], variables), resolve(bgv[0], variables)
            if fg and bg and bg[3] == 1:
                size = px(d.get("font-size", ("", 0))[0]) or 16
                bold = d.get("font-weight", ("400", 0))[0] in ("700", "800", "900", "bold")
                need = 3.0 if size >= 24 or (bold and size >= 18.66) else 4.5
                ratio = color.contrast(fg, bg)
                if ratio < need:
                    f.add("a11y/contrast", d["color"][1], "%.2f:1, needs %.1f" % (ratio, need))


TW_SIZE = {"xs": 12, "sm": 14, "base": 16, "lg": 18, "xl": 20, "2xl": 24, "3xl": 30, "4xl": 36, "5xl": 48, "6xl": 60, "7xl": 72, "8xl": 96, "9xl": 128}
TELLS = [
    ("gradient headline text", r"bg-clip-text|background-clip:\s*text"),
    ("purple/indigo gradient", r"from-(purple|violet|indigo)-\d+|to-(purple|violet|indigo|fuchsia)-\d+"),
    ("sparkle icon", r"<Sparkles?\b|\u2728"),
    ("pulsing dot", r"animate-(ping|pulse)[^\"'`]*rounded-full|rounded-full[^\"'`]*animate-(ping|pulse)"),
    ("coloured left border", r"border-l-(2|4|8)\b"),
    ("blurred glow", r"blur-(2xl|3xl)|filter:\s*blur\((?:[4-9]\d|\d{3})px\)"),
    ("hype headline", r"\b(supercharge|unleash|revolutioni[sz]e|elevate your|seamless(ly)?|next-level|game-changing|unlock the power)\b"),
    ("uncheckable proof", r"trusted by (over )?[\d,]+\s?[k+]?|\b10,?000\+ (users|teams|customers)"),
    ("Get started + Learn more pair", r"(?s)get started.{0,400}learn more"),
    ("waving greeting", r"welcome back[^<\n]{0,40}\U0001F44B"),
    ("eyebrow pill", r"rounded-full[^>]*text-xs[^>]*>|uppercase tracking-(wide|wider|widest)"),
]


def tags(text, names):
    """Opening tags, tolerant of > inside JSX braces and quotes."""
    for m in re.finditer(r"<(%s)(?=[\s/>])" % names, text):
        i, depth, quote = m.end(), 0, None
        while i < len(text):
            ch = text[i]
            if quote:
                quote = None if ch == quote else quote
            elif ch in "\"'`":
                quote = ch
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
            elif ch == ">" and depth <= 0 and text[i - 1] != "=":
                break
            i += 1
        yield m.group(1), text[m.start():i + 1], m.start(), i + 1


def check_markup(f, rn):
    # Only comment forms that cannot be a string such as accept="image/*".
    t = re.sub(r"<!--.*?-->|\{/\*.*?\*/\}|/\*\*.*?\*/|(?m:^)[ \t]*/\*.*?\*/", blank, f.text, flags=re.S)
    if not rn:
        for m in re.finditer(r"<meta[^>]*viewport[^>]*>", t, re.I):
            if re.search(r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b", m.group(0), re.I):
                f.add("a11y/zoom-blocked", m.start())
        labelled = set(re.findall(r"(?:for|htmlFor)=[\"'{]+([\w-]+)", t))
        for name, tag, a, b in tags(t, "input|textarea|Input"):
            kind = (re.search(r"\btype=[\"']([\w-]+)", tag) or [None, "text"])[1]
            ident = " ".join(re.findall(r"\b(?:name|id|autocomplete|autoComplete)=[\"']([^\"']+)", tag)).lower()
            if kind in ("hidden", "submit", "button", "checkbox", "radio", "range", "file"):
                continue
            own = re.search(r"\bid=[\"']([\w-]+)", tag)
            spread = "{..." in tag
            wrapped = t.rfind("<label", 0, a) > t.rfind("</label", 0, a)
            named = re.search(r"aria-label|\blabel=", tag) or (own and own.group(1) in labelled) or wrapped or spread
            if "placeholder" in tag and not named:
                f.add("form/placeholder-label", a)
            if kind == "number" and re.search(NUMERIC_NAME, ident):
                f.add("form/number-for-code", a, ident[:40])
            if re.search(r"onpaste=", tag, re.I) and "preventDefault" in tag:
                f.add("form/paste-blocked", a)
            if (kind in ("email", "password", "tel") or re.search(r"otp|one-time|verification", ident)) and not re.search(r"autocomplete", tag, re.I) and not spread:
                f.add("form/autocomplete", a, kind)
        sized = re.search(r"\bimg\b[^{}]*\{[^}]*(aspect-ratio|height:\s*\d)", t)
        for name, tag, a, b in tags(t, "img"):
            if not re.search(r"\balt\b", tag) and "{..." not in tag:
                f.add("a11y/img-alt", a)
            if not (re.search(r"\bwidth=", tag) and re.search(r"\bheight=", tag)) and not re.search(r"aspect-|\b(size|h)-\d|aspect-ratio|object-cover|\bfill\b", tag) and not sized:
                f.add("layout/img-size", a)
        for name, tag, a, b in tags(t, "button|Button|a"):
            end = t.find("</%s>" % name, b)
            if tag.endswith("/>") or end < 0:
                continue
            body = t[b:end]
            text = re.sub(r"<[^>]*>", "", body).strip()
            if not text and re.search(r"<(svg|i\b|[A-Z]\w*|img)", body) and not re.search(r"aria-label|title=|sr-only|alt=[\"'][^\"']", tag + body) and "{..." not in tag:
                f.add("a11y/icon-button-name", a)
            if name != "a" and re.fullmatch(r"(submit|ok|okay|click here|yes|go)", text, re.I):
                f.add("copy/vague-label", b, text)
        for name, tag, a, b in tags(t, "div|span|li"):
            if re.search(r"\bon[Cc]lick=|@click=|on:click", tag) and not re.search(r"\brole=", tag):
                f.add("a11y/click-non-button", a)
        # Tailwind utilities
        for m in re.finditer(r"class(?:Name)?=(?:\"([^\"]*)\"|'([^']*)'|\{`([^`]*)`\})", t):
            c = next(g for g in m.groups() if g is not None)
            at = m.start()
            words = c.split()
            if re.search(r"(?<![\w-])(focus:)?outline-none(?![\w-])", c) and not re.search(r"(focus(-visible|-within)?|data-(highlighted|focus|focused|active|selected)|data-\[[^\]]*\]|aria-selected):(ring|outline-(?!none)|border|shadow|bg)", c) \
                    and not re.search(r"tabIndex=(\{-1\}|[\"']-1)", t[max(0, at - 120):m.end() + 120]):
                f.add("a11y/focus-removed", at)
            if "transition-all" in words:
                f.add("motion/transition-all", at)
            m2 = re.search(r"(?<![\w:-])duration-\[?(\d+)", c)
            if m2 and int(m2.group(1)) > 500:
                f.add("motion/too-slow", at, m2.group(1) + "ms")
            if "ease-in" in words:
                f.add("motion/ease-in", at)
            if re.search(r"(?<![\w-])(min-h|h)-screen(?![\w-])", c) and not re.search(r"dvh|svh", c):
                f.add("layout/100vh", at)
            if re.search(r"(group-)?hover:(opacity-100|visible|block|flex)\b", c) and re.search(r"(?<![\w:-])(opacity-0|invisible|hidden)(?![\w-])", c) and not re.search(r"focus|pointer-coarse|\[@media|(sm|md|lg):(group-)?hover", c):
                f.add("motion/hover-only", at)
            if re.search(r"(?<![\w-])text-justify\b", c):
                f.add("type/justified", at)
            if re.search(r"animate-|transition", c):
                f.animates = True
            if "motion-reduce:" in c or "motion-safe:" in c:
                f.reduced = True
            for w in words:
                s = re.fullmatch(r"text-(xs|sm|base|lg|[2-9]?xl)", w)
                if s:
                    f.sizes[TW_SIZE[s.group(1)]] += 1
                s = re.fullmatch(r"text-\[(\d+)px\]", w)
                if s:
                    f.sizes[float(s.group(1))] += 1
                s = re.fullmatch(r"-?(?:p|m|gap|space)[xytrbl]?(?:-[xy])?-\[(\d+)px\]", w)
                if s:
                    f.spaces[float(s.group(1))] += 1
        found = [n for n, rx in TELLS if re.search(rx, t, re.I)]
        if len(found) >= 4:
            f.add("slop/stacked-tells", 0, ", ".join(found))
    else:
        for name, tag, a, b in tags(t, "TouchableOpacity|Pressable|TouchableHighlight"):
            m = re.search(r"\b(?:height|width):\s*(%s)\b" % SMALL_NUM, tag)
            if m and "hitSlop" not in tag:
                f.add("a11y/tap-target", a, m.group(1))
            end = t.find("</%s>" % name, b)
            body = t[b:end] if end > 0 else ""
            if re.search(r"<(\w*Icon\w*|Ionicons|Feather|Image)", body) and "<Text" not in body and not re.search(r"accessibilityLabel|aria-label", tag):
                f.add("a11y/icon-button-name", a)
        for name, tag, a, b in tags(t, "TextInput"):
            if re.search(r"email|phone|otp|code", tag, re.I) and not re.search(r"keyboardType|inputMode", tag):
                f.add("form/keyboard-type", a)
            if "placeholder" in tag and not re.search(r"accessibilityLabel|aria-label", tag):
                f.add("form/placeholder-label", a)
        for m in re.finditer(r"\bfontSize:\s*([\d.]+)", t):
            f.sizes[float(m.group(1))] += 1
        for m in re.finditer(r"\b(?:padding|margin|gap)\w*:\s*(\d+)", t):
            f.spaces[float(m.group(1))] += 1
    if re.search(r"prefers-reduced-motion|useReducedMotion|isReduceMotionEnabled|MotionConfig", t):
        f.reduced = True
    if re.search(r"\b(motion\.\w+|useSpring|Animated\.(timing|spring)|withTiming|withSpring)\b", t):
        f.animates = True
    for m in re.finditer(r"initial=\{\{[^}]*\bscale:\s*0\s*[,}]", t):
        f.add("motion/scale-zero", m.start())
    for m in re.finditer(r"ease:\s*[\"']easeIn[\"']|Easing\.in\(", t):
        f.add("motion/ease-in", m.start())
    # Async state coverage, for query hooks whose states are explicit.
    for m in re.finditer(r"const\s*\{([^}]*)\}\s*=\s*use(?:Query|SWR|InfiniteQuery)\w*\s*[(<]", t):
        if not re.search(r"\b(isError|error|status)\b", m.group(1)):
            f.add("state/async-no-error", m.start())
        if not re.search(r"\b(isLoading|isPending|isFetching|status)\b", m.group(1)):
            f.add("state/async-no-loading", m.start())
    check_copy(f, t)


def check_copy(f, t):
    q = r"[\"'>`]\s*"
    for m in re.finditer(q + r"((?:oops[!,.]?\s*)?(?:something went wrong|an error (?:has )?occurred|operation failed|invalid input))[.!]?\s*[\"'<`]", t, re.I):
        f.add("copy/vague-error", m.start(1), m.group(1))
    for m in re.finditer(q + r"(are you sure\??)\s*[\"'<`]", t, re.I):
        f.add("copy/are-you-sure", m.start(1))


def call(text, start):
    """Source of a call from its opening parenthesis to the matching one."""
    i = text.index("(", start)
    depth, j, quote = 0, i, None
    while j < len(text):
        ch = text[j]
        if quote:
            if ch == "\\":
                j += 1
            elif ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if not depth:
                return text[i:j + 1]
        j += 1
    return text[i:]


def check_flutter(f, t):
    for m in re.finditer(r"\bIconButton(?:\.(?:filled|filledTonal|outlined))?\(", t):
        if "tooltip:" not in call(t, m.start()) and "semanticLabel" not in call(t, m.start()):
            f.add("a11y/icon-button-name", m.start(), "IconButton without tooltip")
    for m in re.finditer(r"MaterialTapTargetSize\.shrinkWrap|minimumSize:\s*(?:const\s*)?(?:WidgetStatePropertyAll\()?(?:const\s*)?Size\(\s*[\w.]+\s*,\s*%s\s*\)" % SMALL_NUM, t):
        f.add("a11y/tap-target", m.start())
    for m in re.finditer(r"\bGestureDetector\(", t):
        c = call(t, m.start())
        s = re.search(r"\b(?:height|dimension):\s*(%s)\b" % SMALL_NUM, c[:400])
        if "onTap:" in c and s:
            f.add("a11y/tap-target", m.start(), s.group(1))
    for m in re.finditer(r"\b(?:Future|Stream)Builder(?:<[^(]*>)?\(", t):
        c = call(t, m.start())
        if not re.search(r"hasError|\.error\b", c):
            f.add("state/async-no-error", m.start())
        if not re.search(r"connectionState|hasData|\.data\s*==\s*null|Progress|Skeleton|Shimmer", c):
            f.add("state/async-no-loading", m.start())
    for m in re.finditer(r"\bImage\.network\(", t):
        if "errorBuilder" not in call(t, m.start()):
            f.add("state/image-no-fallback", m.start())
    for m in re.finditer(r"\bText(?:Form)?Field\(", t):
        c = call(t, m.start())
        if re.search(r"hintText:", c) and not re.search(r"\blabel(?:Text)?:|semanticsLabel", c):
            f.add("form/placeholder-label", m.start())
        if re.search(r"\b(email|phone|otp|zip|postcode)", c, re.I) and "keyboardType" not in c:
            f.add("form/keyboard-type", m.start())
    for m in re.finditer(r"[dD]uration:\s*(?:const\s*)?Duration\(\s*(milliseconds|seconds):\s*(\d+)", t):
        before = t[max(0, m.start() - 600):m.start()]
        kinds = re.findall(r"\b(Animated\w+|TweenAnimationBuilder|AnimationController|SnackBar|Timer|Future)\b", before)
        ms = int(m.group(2)) * (1000 if m.group(1) == "seconds" else 1)
        if kinds and kinds[-1].startswith("Animated") and ms > 500:
            f.add("motion/too-slow", m.start(), "%dms" % ms)
    for m in re.finditer(r"\bCurves\.easeIn(?!Out|To)\w*", t):
        f.add("motion/ease-in", m.start())
    for m in re.finditer(r"(?:scaffoldBackgroundColor|backgroundColor):\s*(?:const\s*)?(Colors\.black\b(?!\d)|Color\(0xFF000000\))", t):
        f.add("color/pure-black", m.start())
    for m in re.finditer(r"BoxShadow\(", t):
        c = call(t, m.start())
        a = re.search(r"Colors\.black(?:\.with(?:Opacity\(|Values\(alpha:\s*)(0?\.\d+)|(\d\d)\b|(?=\s*[,)]))", c)
        if a and (float(a.group(1)) if a.group(1) else int(a.group(2)) / 100 if a.group(2) else 1) >= .2:
            f.add("color/heavy-shadow", m.start())
    for m in re.finditer(r"\bfontSize:\s*([\d.]+)", t):
        f.sizes[float(m.group(1))] += 1
    for m in re.finditer(r"FontWeight\.w(\d+)", t):
        f.weights[int(m.group(1))] += 1
    for m in re.finditer(r"(?:EdgeInsets\w*\.(?:all|symmetric|only|fromLTRB)|SizedBox)\(([^()]*)\)", t):
        for n in re.findall(r"(?<![\w.])(\d+(?:\.\d+)?)", m.group(1)):
            if 0 < float(n) <= 64:
                f.spaces[float(n)] += 1
    f.animates |= bool(re.search(r"\bAnimated[A-Z]\w+\(|AnimationController\(|TweenAnimationBuilder", t))
    f.reduced |= bool(re.search(r"disableAnimations", t))


def check_swift(f, t):
    for m in re.finditer(r"\.easeIn\b|\.curveEaseIn\b", t):
        f.add("motion/ease-in", m.start())
    for m in re.finditer(r"\.(?:easeOut|easeInOut|linear|easeIn)\(duration:\s*([\d.]+)\)", t):
        if float(m.group(1)) > .5 and "repeat" not in t[m.end():m.end() + 30]:
            f.add("motion/too-slow", m.start(), "%ss" % m.group(1))
    for m in re.finditer(r"\bButton\b[^\n]*\{", t):
        block = t[m.start():m.start() + 500]
        nxt = re.search(r"\n\s*(?:Button|Text|HStack|VStack|struct|var|func)\b", block[10:])
        block = block[:nxt.start() + 10] if nxt and "Image(" in block[:nxt.start() + 10] else block
        if "Image(systemName" in block and not re.search(r"Text\(|Label\(|accessibilityLabel|Button\(\"", block):
            f.add("a11y/icon-button-name", m.start())
        s = re.search(r"\.frame\(width:\s*(%s),\s*height:\s*(%s)\)" % (SMALL_NUM, SMALL_NUM), block)
        if s and "contentShape" not in block:
            f.add("a11y/tap-target", m.start(), "%sx%s" % s.groups())
    for m in re.finditer(r"\bAsyncImage\(", t):
        if not re.search(r"phase|\.failure|placeholder", t[m.start():m.start() + 400]):
            f.add("state/image-no-fallback", m.start())
    for m in re.finditer(r"\bTextField\(\s*\"([^\"]*(?:email|phone|code|zip)[^\"]*)\"", t, re.I):
        if "keyboardType" not in t[m.start():m.start() + 400]:
            f.add("form/keyboard-type", m.start(), m.group(1))
    for m in re.finditer(r"\.shadow\(color:\s*\.black(?:\.opacity\(([\d.]+)\))?", t):
        if float(m.group(1) or 1) >= .2:
            f.add("color/heavy-shadow", m.start())
    for m in re.finditer(r"\.font\(\.system\(size:\s*([\d.]+)", t):
        f.sizes[float(m.group(1))] += 1
    for m in re.finditer(r"\.padding\((?:\.\w+,\s*)?(\d+)\)|spacing:\s*(\d+)", t):
        f.spaces[float(m.group(1) or m.group(2))] += 1
    f.animates |= bool(re.search(r"withAnimation|\.animation\(", t))
    f.reduced |= "accessibilityReduceMotion" in t or "isReduceMotionEnabled" in t


def check_compose(f, t):
    for m in re.finditer(r"\bIconButton\(", t):
        block = t[m.start():m.start() + 400]
        if re.search(r"contentDescription\s*=\s*null", block):
            f.add("a11y/icon-button-name", m.start())
    for m in re.finditer(r"\.size\(\s*(%s)\.dp\s*\)[^\n]*\.clickable|\.clickable[^\n]*\.size\(\s*(%s)\.dp" % (SMALL_NUM, SMALL_NUM), t):
        f.add("a11y/tap-target", m.start(), (m.group(1) or m.group(2)) + "dp")
    for m in re.finditer(r"\btween(?:<[^>]*>)?\(\s*(?:durationMillis\s*=\s*)?(\d+)", t):
        if int(m.group(1)) > 500 and "infiniteRepeatable" not in t[max(0, m.start() - 80):m.start()]:
            f.add("motion/too-slow", m.start(), m.group(1) + "ms")
    for m in re.finditer(r"\bFastOutLinearInEasing\b|\bEaseIn\b", t):
        f.add("motion/ease-in", m.start())
    for m in re.finditer(r"\bAsyncImage\(", t):
        if not re.search(r"\berror\s*=", call(t, m.start())):
            f.add("state/image-no-fallback", m.start())
    for m in re.finditer(r"\bTextField\(", t):
        c = call(t, m.start())
        if re.search(r"placeholder\s*=", c) and not re.search(r"\blabel\s*=", c):
            f.add("form/placeholder-label", m.start())
    for m in re.finditer(r"fontSize\s*=\s*([\d.]+)\.sp", t):
        f.sizes[float(m.group(1))] += 1
    for m in re.finditer(r"(?:padding|spacedBy|Spacer)\([^)]*?(\d+)\.dp", t):
        f.spaces[float(m.group(1))] += 1
    f.animates |= bool(re.search(r"animate\w+AsState|AnimatedVisibility|updateTransition", t))
    f.reduced |= "ANIMATOR_DURATION_SCALE" in t


def collect(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
        for root, dirs, files in os.walk(p):
            dirs[:] = sorted(d for d in dirs if d not in SKIP and not d.startswith("."))
            for n in sorted(files):
                if os.path.splitext(n)[1].lower() in WEB | set(NATIVE) and not SKIP_FILE.search(n):
                    yield os.path.join(root, n)


def lint(paths):
    files, variables = [], {}
    for p in collect(paths):
        try:
            with open(p, encoding="utf-8") as h:
                files.append(File(p, h.read()))
        except (UnicodeDecodeError, OSError) as e:
            print("skipped %s: %s" % (p, e), file=sys.stderr)
    for f in files:
        if f.ext in WEB:
            for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)(?=[;}])", f.text):
                variables.setdefault(k, v.strip())  # first definition = light theme
    for f in files:
        if f.ext in WEB:
            if f.ext in MARKUP:
                rn = "react-native" in f.text
                jsx_like = f.ext not in (".js", ".ts") or re.search(r"<[A-Za-z][^>]*>", f.text)
                if jsx_like:
                    check_markup(f, rn)
                for m in re.finditer(r"<style[^>]*>(.*?)</style>", f.text, re.S | re.I):
                    check_css(f, m.group(1), m.start(1), variables)
            else:
                check_css(f, f.text, 0, variables)
        else:
            kind = NATIVE[f.ext]
            t = re.sub(r"/\*.*?\*/", blank, f.text, flags=re.S)
            t = re.sub(r"(?m)(?<!:)//[^\n]*", blank, t)
            {"flutter": check_flutter, "swiftui": check_swift, "compose": check_compose}[kind](f, t)
            check_copy(f, t)
    found = [dict(path=f.path, line=l, rule=r, severity=R[r][0], message=R[r][1], detail=d, fix=R[r][2])
             for f in files for l, r, d in sorted(set(f.hits))]

    def project(rule, detail):
        found.append(dict(path="(project)", line=0, rule=rule, severity=R[rule][0], message=R[rule][1], detail=detail, fix=R[rule][2]))

    if any(f.animates for f in files) and not any(f.reduced for f in files):
        project("a11y/reduced-motion", "")
    total = defaultdict(Counter)
    for f in files:
        for k in ("sizes", "greys", "weights", "spaces"):
            total[k].update(getattr(f, k))
    sizes = sorted(total["sizes"])
    if len(sizes) > 8:
        project("type/size-sprawl", "%d sizes: %s" % (len(sizes), " ".join("%g" % s for s in sizes)))
    near = ["%g/%g" % (a, b) for a, b in zip(sizes, sizes[1:]) if a >= 13 and b / a < 1.1]
    if near:
        project("type/near-miss", " ".join(near))
    if len(total["weights"]) > 3:
        project("type/weight-sprawl", " ".join(map(str, sorted(total["weights"]))))
    if len(total["greys"]) > 11:
        project("color/grey-sprawl", "%d greys outside your tokens" % len(total["greys"]))
    n = sum(total["spaces"].values())
    off = {k: v for k, v in total["spaces"].items() if k > 2 and k % 4}
    if n >= 10 and sum(off.values()) / n > .15:
        top = sorted(off.items(), key=lambda kv: (-kv[1], kv[0]))[:6]
        project("space/off-grid", "%d%% off grid: %s" % (100 * sum(off.values()) / n, ", ".join("%g x%d" % kv for kv in top)))
    return found, len(files)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("paths", nargs="*")
    p.add_argument("--json", action="store_true")
    p.add_argument("--only", default="", help="comma-separated groups or rule ids")
    p.add_argument("--max-warnings", type=int, default=-1)
    p.add_argument("--quiet", action="store_true", help="errors only")
    p.add_argument("--list-rules", action="store_true")
    a = p.parse_args()
    if a.list_rules:
        for k, (sev, msg, fix) in sorted(R.items()):
            print("%-5s  %-24s %s. Fix: %s" % (sev, k, msg, fix))
        return 0
    if not a.paths:
        p.error("give at least one file or folder")
    missing = [x for x in a.paths if not os.path.exists(x)]
    if missing:
        p.error("not found: " + ", ".join(missing))
    found, n = lint(a.paths)
    if not n:
        print("error: no supported UI files in " + ", ".join(a.paths), file=sys.stderr)
        return 2
    only = [x.strip() for x in a.only.split(",") if x.strip()]
    if only:
        found = [x for x in found if x["rule"] in only or x["rule"].split("/")[0] in only]
    if a.quiet:
        found = [x for x in found if x["severity"] == "error"]
    rank = {"error": 0, "warn": 1, "info": 2}
    found.sort(key=lambda x: (rank[x["severity"]], x["path"], x["line"], x["rule"]))
    c = Counter(x["severity"] for x in found)
    if a.json:
        print(json.dumps({"files": n, "counts": {k: c[k] for k in rank}, "findings": found}, indent=2))
    else:
        for x in found:
            loc = "%s:%d" % (x["path"], x["line"]) if x["line"] else x["path"]
            print("%-5s %s  %s: %s%s\n      fix: %s" % (x["severity"], loc, x["rule"], x["message"], " (%s)" % x["detail"] if x["detail"] else "", x["fix"]))
        print("\n%d files, %d errors, %d warnings, %d info" % (n, c["error"], c["warn"], c["info"]))
    return 1 if c["error"] or (0 <= a.max_warnings < c["warn"]) else 0


if __name__ == "__main__":
    sys.exit(main())
