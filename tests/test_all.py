#!/usr/bin/env python3
"""python3 tests/test_all.py            # needs only Python; adds browser tests when Chrome and Node are present"""
import functools
import http.server
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, "skills/ui-ux-craft/scripts")
FIX = os.path.join(ROOT, "tests/fixtures")
OFFER = os.path.join(ROOT, "skills/conversion-psychology/scripts/offer_audit.py")
ACCENT = os.path.join(ROOT, "skills/art-direction/scripts/accent.py")
sys.path.insert(0, UI)
sys.dont_write_bytecode = True
import _color  # noqa: E402
import screen_balance  # noqa: E402
import state_matrix  # noqa: E402
import ui_lint  # noqa: E402

CHROME = os.environ.get("CHROME", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
BROWSER = bool(shutil.which("node")) and os.path.exists(CHROME)


def run(*cmd):
    p = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    return p.returncode, p.stdout, p.stderr


def rules(path):
    return {f["rule"] for f in ui_lint.lint([os.path.join(FIX, path)])[0]}


def png(path, rows, filt=0):
    raw, prev = b"", bytes(len(rows[0]) * 3)
    for r in rows:
        line = bytes(v for p in r for v in p)
        body = bytes((a - b) & 255 for a, b in zip(line, prev)) if filt == 2 else line
        raw, prev = raw + bytes([filt]) + body, line

    def chunk(k, d):
        return struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    with open(path, "wb") as h:
        h.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", len(rows[0]), len(rows), 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Color(unittest.TestCase):
    def test_known_contrast(self):
        self.assertAlmostEqual(_color.contrast(_color.parse("#000"), _color.parse("#fff")), 21, 2)
        self.assertAlmostEqual(_color.contrast(_color.parse("#767676"), _color.parse("#fff")), 4.54, 2)

    def test_round_trip(self):
        for h in ("#0f766e", "#ffde00", "#4f46e5", "#808080"):
            self.assertEqual(_color.lch_hex(*_color.rgb_to_oklch(_color.parse(h))), h)

    def test_copies_match(self):
        with open(os.path.join(UI, "_color.py")) as a, open(os.path.join(os.path.dirname(ACCENT), "_color.py")) as b:
            self.assertEqual(a.read(), b.read())

    def test_contrast_exit_codes(self):
        self.assertEqual([run(sys.executable, UI + "/contrast.py", *a)[0] for a in (("#000", "#fff"), ("#aaa", "#fff"), ("nope", "#fff"))], [0, 1, 2])

    def test_tokens_verify_for_awkward_brands(self):
        for brand in ("#ffde00", "#000", "#fff", "#00ff88", "#4f46e5"):
            for fmt in ("css", "dart", "swift", "json"):
                self.assertEqual(run(sys.executable, UI + "/tokens.py", brand, "--format", fmt)[0], 0, (brand, fmt))


class Lint(unittest.TestCase):
    EXPECT = {
        "web/bad.html": "a11y/focus-removed a11y/zoom-blocked a11y/icon-button-name a11y/img-alt a11y/click-non-button a11y/contrast a11y/tap-target a11y/reduced-motion form/input-zoom form/number-for-code form/paste-blocked form/placeholder-label form/autocomplete motion/transition-all motion/layout-property motion/too-slow motion/ease-in motion/scale-zero motion/press-depth motion/hover-scale motion/hover-only color/heavy-shadow color/generic-gradient type/justified layout/100vh layout/z-index layout/img-size copy/vague-label copy/vague-error copy/are-you-sure",
        "web/bad.tsx": "slop/stacked-tells state/async-no-error state/async-no-loading a11y/focus-removed motion/scale-zero layout/100vh",
        "flutter/bad.dart": "a11y/icon-button-name state/async-no-error state/async-no-loading state/image-no-fallback form/placeholder-label form/keyboard-type motion/too-slow motion/ease-in a11y/tap-target color/heavy-shadow copy/vague-error a11y/reduced-motion",
        "swiftui/bad.swift": "a11y/icon-button-name a11y/tap-target state/image-no-fallback form/keyboard-type color/heavy-shadow motion/ease-in motion/too-slow a11y/reduced-motion",
        "compose/bad.kt": "a11y/icon-button-name a11y/tap-target state/image-no-fallback form/placeholder-label motion/too-slow motion/ease-in a11y/reduced-motion",
        "rn/bad.tsx": "a11y/tap-target a11y/icon-button-name form/keyboard-type form/placeholder-label",
    }

    def test_bad_files_are_caught(self):
        for path, want in self.EXPECT.items():
            self.assertEqual(set(want.split()) - rules(path), set(), path)

    def test_good_files_are_quiet(self):
        for path in ("web/good.tsx", "flutter/good.dart", "swiftui/good.swift", "compose/good.kt", "rn/good.tsx"):
            self.assertEqual(rules(path), set(), path)

    def test_sprawl_and_remaining_rules(self):
        with tempfile.TemporaryDirectory() as d:
            css = "body{background:#000}" + "".join(".a%d{font-size:%dpx;padding:%dpx;font-weight:%d00;color:#%02x%02x%02x}" % (i, 12 + i, 5 + 2 * i, i % 9 + 1, 40 + i * 12, 40 + i * 12, 40 + i * 12) for i in range(13))
            with open(d + "/a.css", "w") as h:
                h.write(css)
            got = {f["rule"] for f in ui_lint.lint([d])[0]}
            self.assertLessEqual({"type/size-sprawl", "type/near-miss", "type/weight-sprawl", "space/off-grid", "color/grey-sprawl", "color/pure-black"}, got)

    def test_every_rule_is_tested(self):
        covered = set(" ".join(self.EXPECT.values()).split()) | {"type/size-sprawl", "type/near-miss", "type/weight-sprawl", "space/off-grid", "color/grey-sprawl", "color/pure-black"}
        self.assertEqual(set(ui_lint.R) - covered, set())

    def test_suppression_and_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            p = d + "/a.css"
            for text, code in ((".x{color:#aaa;background:#fff}", 1), ("/* ui-lint-ignore a11y/contrast: decorative */\n.x{color:#aaa;background:#fff}", 0), ("/* ui-lint-ignore motion/ease-in */\n.x{color:#aaa;background:#fff}", 1)):
                with open(p, "w") as h:
                    h.write(text)
                self.assertEqual(run(sys.executable, UI + "/ui_lint.py", p)[0], code, text)
        self.assertEqual(run(sys.executable, UI + "/ui_lint.py", "/no/such/dir")[0], 2)

    def test_css_variables_resolve(self):
        with tempfile.TemporaryDirectory() as d:
            with open(d + "/a.css", "w") as h:
                h.write(":root{--a:#aaa;--b:#fff}.x{color:var(--a);background:var(--b)}")
            self.assertIn("a11y/contrast", {f["rule"] for f in ui_lint.lint([d])[0]})


class Screens(unittest.TestCase):
    def test_state_matrix(self):
        rows = dict(state_matrix.scan([FIX + "/web/good.tsx", FIX + "/web/bad.tsx"]))
        self.assertTrue(rows[FIX + "/web/good.tsx"]["error"] and rows[FIX + "/web/good.tsx"]["loading"])
        self.assertFalse(rows[FIX + "/web/bad.tsx"]["loading"])
        self.assertEqual(run(sys.executable, UI + "/state_matrix.py", FIX + "/web/bad.tsx", "--require", "error,loading")[0], 1)

    def test_balance_measures_known_areas(self):
        W, S, A = (250, 250, 250), (225, 228, 232), (220, 60, 20)
        rows = [[A if y < 40 and x < 40 else S if y >= 140 else W for x in range(200)] for y in range(200)]
        with tempfile.TemporaryDirectory() as d:
            for filt in (0, 2):
                png(d + "/a.png", rows, filt)
                r = screen_balance.analyse(screen_balance.read_png(d + "/a.png"))
                self.assertAlmostEqual(r["accent_pct"], 4, 0)
                self.assertAlmostEqual(r["background_pct"], 66, 0)
                self.assertAlmostEqual(r["secondary_pct"], 30, 0)
            loud = [[(255, 0, 60) if (x // 25 + y // 25) % 2 else (0, 90, 255) for x in range(200)] for y in range(200)]
            png(d + "/b.png", loud)
            self.assertEqual(run(sys.executable, UI + "/screen_balance.py", d + "/b.png", "--strict")[0], 1)


class Offer(unittest.TestCase):
    def test_scores(self):
        code, out, _ = run(sys.executable, OFFER, FIX + "/offer/good.html", "--json")
        good = json.loads(out)
        self.assertEqual((code, good["score"], good["trust"]), (0, 10, []))
        code, out, _ = run(sys.executable, OFFER, FIX + "/offer/bad.html", "--json")
        bad = json.loads(out)
        self.assertEqual((code, bad["score"]), (1, 0))
        self.assertLessEqual({"confirm-shaming", "invented live numbers", "countdown that restarts", "extra already ticked", "trial with no reminder", "subscription without a way out"}, {t["pattern"] for t in bad["trust"]})

    def test_copy_in_scripts_is_read_but_code_is_not(self):
        with tempfile.TemporaryDirectory() as d:
            with open(d + "/a.html", "w") as h:
                h.write("<button id=b></button><p>7-day free trial. Cancel any time.</p><script>// start free now\nconst t=`$0 today. $39.99 on ${date}, then every year`; const r='We remind you before the trial ends'; const s='52% less than monthly'</script>")
            j = json.loads(run(sys.executable, OFFER, d + "/a.html", "--json")[1])
        self.assertEqual(j["trust"], [])
        self.assertEqual({r["name"] for r in j["rungs"] if r["met"]}, {"price anchor", "objections"})

    def test_accent(self):
        out = run(sys.executable, ACCENT, "pair", "#0b1f4d", "#dff1f5")[1]
        for h in re.findall(r"^  \S.*?(#\w{6})", out, re.M):
            self.assertGreaterEqual(_color.contrast(_color.parse(h), _color.parse("#0b1f4d")), 3)
        self.assertIn("Muddy", run(sys.executable, ACCENT, "gradient", "#0000ff", "#ffff00")[1])
        self.assertIn("Fine", run(sys.executable, ACCENT, "gradient", "#0000ff", "#0044ff")[1])


class Package(unittest.TestCase):
    LENSES = {"refactoring-ui", "on-web-typography", "dont-make-me-think", "design-of-everyday-things", "apple-hig-review", "microinteractions", "top-design", "lean-ux", "steve-jobs-design-review"}

    def test_nine_lens_skills_exist_and_are_routed(self):
        with open(ROOT + "/skills/ui-ux-craft/references/lenses.md") as h:
            routes = h.read()
        for name in self.LENSES:
            self.assertTrue(os.path.exists(ROOT + "/skills/%s/SKILL.md" % name), name)
            self.assertIn("`%s`" % name, routes)

    def test_twenty_principles(self):
        with open(ROOT + "/skills/conversion-psychology/references/principles.md") as h:
            s = h.read().lower()
        self.assertEqual(len(re.findall(r"^\| \d+ \|", s, re.M)), 20)
        for p in ("loss aversion", "price anchoring", "decoy", "endowed progress", "social proof", "ikea", "fomo", "sunk cost", "fresh start", "tamagotchi", "social currency", "identity"):
            self.assertIn(p, s)

    def test_skills_are_well_formed(self):
        for name in os.listdir(ROOT + "/skills"):
            base = os.path.join(ROOT, "skills", name)
            with open(base + "/SKILL.md", encoding="utf-8") as h:
                s = h.read()
            self.assertRegex(s, r"\A---\nname: %s\ndescription: .{50,1024}\n---\n" % name)
            for script in re.findall(r"`(\w+\.(?:py|mjs))\b", s):
                self.assertTrue(any(script in os.listdir(os.path.join(ROOT, "skills", n, "scripts")) for n in ("ui-ux-craft", "conversion-psychology", "art-direction")), script)
            for ref in re.findall(r"`(\.\./[\w./-]+)`", s):
                self.assertTrue(os.path.exists(os.path.join(base, ref)), ref)
            if name in self.LENSES:
                continue
            for ref in re.findall(r"(?:references|scripts|assets)/[\w-]+\.\w+", s):
                self.assertTrue(os.path.exists(os.path.join(base, ref)), ref)
            for f in os.listdir(base + "/references"):
                self.assertIn("references/" + f, s)


@unittest.skipUnless(BROWSER, "Chrome or Node not found")
class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.url = "http://127.0.0.1:%d/" % cls.srv.server_port

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_bad_page(self):
        code, out, err = run("node", UI + "/render_audit.mjs", self.url + "tests/fixtures/web/bad.html", "--json")
        self.assertEqual(code, 1, err)
        got = {f["rule"] for f in json.loads(out)["findings"]}
        self.assertLessEqual({"layout/overflow-x", "a11y/contrast", "a11y/tap-target", "a11y/focus-invisible", "form/input-zoom", "form/no-label", "shape/concentric", "state/broken-image"}, got)

    def test_focus_ring_on_wrapper_counts(self):
        with tempfile.TemporaryDirectory() as d:
            for ring, want in (("label:has(input:focus-visible){outline:3px solid #000}", False), ("", True)):
                with open(d + "/a.html", "w") as h:
                    h.write("<html lang=en><style>input{appearance:none;outline:none;width:44px;height:44px}%s</style><label><input type=radio name=p>Yearly</label></html>" % ring)
                out = run("node", UI + "/render_audit.mjs", d + "/a.html", "--json")[1]
                self.assertEqual("a11y/focus-invisible" in out, want)

    def test_demo_is_clean(self):
        code, out, err = run("node", UI + "/render_audit.mjs", self.url + "examples/demo.html", "--strict")
        self.assertEqual(code, 0, out + err)

    def test_unreachable_is_not_a_pass(self):
        self.assertEqual(run("node", UI + "/render_audit.mjs", "http://127.0.0.1:9/")[0], 2)

    def test_motion(self):
        code, out, err = run("node", ROOT + "/tests/motion_test.mjs", self.url + "examples/demo.html")
        self.assertEqual(code, 0, out + err)


if __name__ == "__main__":
    unittest.main()
