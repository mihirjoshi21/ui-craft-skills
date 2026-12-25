#!/usr/bin/env python3
"""Score a paywall or pricing screen out of 10, and flag manipulative patterns.

  offer_audit.py paywall_screen.dart
  offer_audit.py pricing.html Plans.tsx strings.json    # files are read as one screen
  offer_audit.py paywall.txt --json
  # Text written by JavaScript? Score the rendered page instead:
  # node ../../ui-ux-craft/scripts/render_audit.mjs <url> --text page.txt && offer_audit.py page.txt
Five rungs, 2 points each: outcome copy, price anchor, social proof, objections, CTA.
The score is evidence found in the source, not a conversion forecast.
Include the strings file if copy is localised. Exit 1 if a trust problem is found.
"""
import argparse
import html
import json
import os
import re
import sys

MONEY = r"(?:US|CA|A)?[$€£₹]\s?\d[\d,]*(?:\.\d\d)?"
OUTCOME = r"\b(so you|you(?:'ll| will| can)|your (?:first|next|best)|in (?:just )?\d+ (?:minutes|days|weeks)|get (?:back|your|more)|finally|without (?:the|having|losing))\b"
ANCHOR = [("per-day or per-week framing", r"(?:%s|\d+ cents)\s?(?:per|a|/)\s?(?:day|week)\b|less than (?:a|one|your) \w+" % MONEY),
          ("yearly saving shown", r"save\s+(?:\d+\s?%%|%s)|%s\s+off\b|\d+\s?%% (?:off|less)" % (MONEY, MONEY)),
          ("old price next to new", r"line-through|<(?:s|del)>|lineThrough|strikethrough"),
          ("compared with a known cost", r"(?:price|cost) of (?:a|one|two)|vs\.? %s" % MONEY)]
PROOF = [("rating with a count", r"\d\.\d\s*(?:★|stars?|/\s?5)?[^\n]{0,30}\b(?:ratings|reviews)|[\d,.]+[KkMm]?\+?\s+(?:ratings|reviews)"),
         ("named quote or testimonial", r"testimonial|blockquote|<cite|[“\"][^”\"\n]{25,}[”\"]\s*(?:,|—|-|–)\s*[A-Z]\w+"),
         ("award or authority", r"\b(?:App of the Day|Design Award|Editors.? Choice|featured (?:in|by))\b")]
OBJECTION = [("can I get out", r"cancel (?:any\s?time|in)|no commitment"),
             ("will you warn me", r"remind(?:er)?\b[^\n]{0,60}(?:trial|before)|before your trial ends"),
             ("can I get a refund", r"refund|money.?back|guarantee"),
             ("is it worth it", r"\bfaq\b|frequently asked|worth it\?|free (?:trial|plan)|try (?:it )?free")]
VAGUE = r"^(?:submit|continue|subscribe|buy|ok|next|upgrade|purchase)$"
VERB = r"\b(?:start|try|get|unlock|create|join|begin|build|claim|keep|pay)\b\s+\w+"

TRUST = [
    ("confirm-shaming", r"no,? thanks?,? (?:i|i'?ll|i'?d)\b[^\"'<\n]{3,60}|i (?:hate|don'?t (?:want|like|need)) (?:to )?(?:sav|money|discount|better|grow|success)\w*[^\"'<\n]{0,30}", "Decline should read: No thanks"),
    ("invented live numbers", r"(?:random|Random\(\)|nextInt)[^\n]{0,80}(?:view|watch|bought|stock|left|people)|(?:view|watch|bought|stockLeft|peopleViewing)\w*\s*[:=][^\n]{0,60}(?:Math\.random|Random\(|nextInt|\.random\()", "Show real numbers or none"),
    ("countdown that restarts", r"(?:timeLeft|countdown|secondsLeft|remaining)\w*\s*(?:<=?|===?)\s*0[^\n]{0,60}(?:set\w+\(|=\s*)\s*\(?\d+|(?:timeLeft|countdown|secondsLeft|timer)[^\n]{0,40}useState\(\s*\d+", "Count down only to a real, stored end date"),
    ("extra already ticked", r"(?:insurance|protection|donation|newsletter|marketing|add-?on|warranty)[^\n]{0,120}(?:defaultChecked|checked(?:=\"?(?:true|checked))?(?=[\s/>])|value:\s*true)|(?:defaultChecked|\bchecked\b)[^\n]{0,120}(?:insurance|protection|donation|newsletter|marketing|add-?on|warranty)", "Leave extras unticked"),
    ("fee added late", r"(?:service|processing|booking|convenience) fee[^\n]{0,40}(?:checkout|final|last step)", "Show the full price first"),
]


def visible(text, ext):
    """Text a person could read, roughly, plus the raw source for structure."""
    if ext in (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"):
        text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
    return html.unescape(text)


def ctas(text):
    out = []
    for rx in (r"<(?:button|Button|a)\b[^>]*>(.*?)</(?:button|Button|a)>", r"(?:FilledButton|ElevatedButton|TextButton|CupertinoButton\w*|PrimaryButton)[\s\S]{0,400}?Text\(\s*['\"]([^'\"]+)", r"Button\(\s*\"([^\"]+)\"", r"(?im)^[ \t]*(?:cta|button)[ \t]*:[ \t]*([^\n]+)$"):
        for m in re.finditer(rx, text, re.S):
            s = " ".join(re.sub(r"<[^>]*>|\{[^}]*\}", " ", m.group(1)).split())
            if s:
                out.append(s)
    return out


def find(rules, text):
    return [name for name, rx in rules if re.search(rx, text, re.I)]


def audit(text, code=""):
    """text is what people read; code is script source, searched only for trust patterns."""
    labels = ctas(text)
    good = [l for l in labels if re.search(VERB, l, re.I) and not re.match(VAGUE, l, re.I)]
    outcome = re.findall(OUTCOME, text, re.I)
    rungs = [
        ("outcome copy", len(outcome) >= 2, "%d outcome phrases" % len(outcome), "Say what changes for the buyer, not what the plan contains"),
        ("price anchor", bool(find(ANCHOR, text)) and bool(re.search(MONEY, text) or re.search(r"priceString|localizedPrice|displayPrice|formattedPrice", text)), ", ".join(find(ANCHOR, text)), "Put the price beside something familiar, or show yearly against monthly"),
        ("social proof", bool(find(PROOF, text)), ", ".join(find(PROOF, text)), "Add a real rating with its count, or a named quote with a result"),
        ("objections", len(find(OBJECTION, text)) >= 2, ", ".join(find(OBJECTION, text)), "Answer at least two: worth it, refund, forgetting to cancel"),
        ("clear CTA", bool(good), "; ".join(dict.fromkeys(good[:3])), "Verb plus outcome, large, accent colour, repeated after long sections"),
    ]
    trust = []
    for name, rx, fix in TRUST:
        for m in re.finditer(rx, text + "\n" + code, re.I):
            trust.append(dict(pattern=name, line=text.count("\n", 0, m.start()) + 1, found=" ".join(m.group(0).split())[:90], fix=fix))
    if re.search(r"free trial|trial (?:ends|period)|\btry (?:it )?free|\d+[- ]days? free", text, re.I):
        if not re.search(r"(?:then|after|renews?|billed)\b[^\n]{0,60}(?:%s|price|\{|\$)|%s[^\n]{0,40}\b(?:then|charged|renews|after|(?:on|until) (?:…|[A-Z][a-z]{2}))" % (MONEY, MONEY), text, re.I):
            trust.append(dict(pattern="trial without the later price", line=0, found="", fix="Say the price and the date it starts, next to the button"))
        if not re.search(r"remind|before (?:your|the) trial ends|notify", text, re.I):
            trust.append(dict(pattern="trial with no reminder", line=0, found="", fix="Promise a reminder two days before, and send it"))
    if re.search(r"subscri|renew|per month|/mo\b|monthly", text, re.I) and not re.search(r"cancel", text, re.I):
        trust.append(dict(pattern="subscription without a way out", line=0, found="", fix="Say how to cancel; it should take as few taps as joining"))
    return rungs, trust


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--json", action="store_true")
    p.add_argument("--min-score", type=int, default=0)
    a = p.parse_args()
    parts, code = [], []
    for f in a.files:
        try:
            with open(f, encoding="utf-8") as h:
                raw = h.read()
            parts.append(visible(raw, os.path.splitext(f)[1].lower()))
            # Copy inside scripts counts; the code around it is only checked for tricks.
            for js in re.findall(r"<script\b[^>]*>(.*?)</script>", raw, re.S | re.I):
                code.append(js)
                js = re.sub(r"(?m)(?<!:)//[^\n]*|/\*.*?\*/", " ", js)
                for m in re.finditer(r"`([^`]*)`|\"([^\"\n]*)\"|'([^'\n]*)'", js):
                    parts.append(re.sub(r"\$\{[^}]*\}", "…", next(g for g in m.groups() if g is not None)))
        except (OSError, UnicodeDecodeError) as e:
            print("error: %s" % e, file=sys.stderr)
            return 2
    whole = "\n".join(parts)
    if re.search(r"l10n\.|AppLocalizations|NSLocalizedString|String\(localized:|stringResource\(|\buseTranslations?\b|\bt\([\"'][\w.-]+[\"']\)", whole) and not any(f.endswith((".json", ".arb", ".strings", ".xcstrings", ".xml")) for f in a.files):
        print("warning: copy is localised, so this score is too low. Add the strings file, e.g. app_en.arb", file=sys.stderr)
    rungs, trust = audit(whole, "\n".join(code))
    score = 2 * sum(ok for _, ok, _, _ in rungs)
    if a.json:
        print(json.dumps(dict(score=score, rungs=[dict(name=n, met=ok, evidence=e, fix=None if ok else x) for n, ok, e, x in rungs], trust=trust), indent=2))
    else:
        print("Score %d/10" % score)
        for n, ok, e, x in rungs:
            print("  %s %-13s %s" % ("+2" if ok else " 0", n, e if ok else x))
        print("\nTrust problems: %d" % len(trust))
        for t in trust:
            print("  %s%s%s\n    fix: %s" % (t["pattern"], " (line %d)" % t["line"] if t["line"] and len(a.files) == 1 else "", ": " + t["found"] if t["found"] else "", t["fix"]))
    return 1 if trust or score < a.min_score else 0


if __name__ == "__main__":
    sys.exit(main())
