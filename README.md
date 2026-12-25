# ui-craft-skills

Twelve Claude skills for product design, with scripts that measure the result instead of trusting an opinion.

| Skill | Use it for | Scripts |
|---|---|---|
| `ui-ux-craft` | Building, polishing and auditing UI on web, Flutter, SwiftUI, Compose, React Native | 6 checks and generators |
| `conversion-psychology` | Paywalls, pricing, onboarding, store listings, without dark patterns | `offer_audit.py` |
| `art-direction` | A distinct look, accent colours, posters, image prompts | `accent.py` |

Nine focused review skills, each an original checklist inspired by a book, guideline or style of critique:

| Skill | Use it when |
|---|---|
| `refactoring-ui` | It works but looks amateur |
| `on-web-typography` | Text is tiring to read, or you are choosing fonts |
| `dont-make-me-think` | People get lost |
| `design-of-everyday-things` | People make errors |
| `apple-hig-review` | An app does not feel native on Apple devices |
| `microinteractions` | One control feels flat |
| `top-design` | Good, not yet memorable |
| `lean-ux` | Unsure it is worth building |
| `steve-jobs-design-review` | Too many ideas |

To audit a site with several of them, ask for a full audit; `ui-ux-craft` picks the ones that fit.

## See it in action

Four briefs. For each, two fresh sessions got the same model and the same prompt, one run each. The second was also told to use the skills. Nothing was edited, re-run or left out.

| | Lint warnings | Text sizes on desktop | Sizes too close to tell apart | Offer score | Time to make |
|---|---|---|---|---|---|
| **Landing page** | 2 → 0 | 11 → 7 | 4 → 0 pairs | 2 → 2 | 2 min 10 s → 5 min 54 s |
| **Data table** | 2 → 0 | 5 → 5 | 1 → 0 pairs | n/a | 5 min 22 s → 7 min 43 s |
| **Checkout** | 4 → 0 | 12 → 6 | 5 → 0 pairs | n/a | 2 min 23 s → 5 min 20 s |
| **Paywall** | 1 → 0 | 6 → 4 | 4 → 0 pairs | 6 → 6 | 1 min 54 s → 7 min 42 s |

*Without → with, measured by the scripts in this repo.*

The model already makes decent pages alone. The skills mostly buy consistency: fewer sizes, clearer priorities, more states tested. They take two to four times as long in most cases, and they did not raise the offer score, because they will not invent reviews or terms. Those sessions were told to run these same checks, so a clean result shows the checks were followed, not that the design is better. Judge that from the pictures. Four examples are not a benchmark.

### Landing page

Tidewater, a booking app for boat hire. Skills: `ui-ux-craft`, `conversion-psychology`, `art-direction`.

The tide curve becomes the layout instead of a chart in a box, sign-up buttons get a colour of their own, and prices lead the pricing section.

**Desktop**

![Landing page without the skills, left, and with them, right](examples/comparison/landing/desktop.png)

**Phone**

![Landing page without the skills, left, and with them, right](examples/comparison/landing/phone.png)

[Full pages](examples/comparison/README.md#landing-page)

### Data table

Ledgerly, invoices for freelancers. Skills: `ui-ux-craft`, `design-of-everyday-things`.

Overdue invoices come first and say how late they are, with an icon as well as a colour. A very long client name is in the sample data, so wrapping is proven. The page without the skills has the clearer split bar for overdue and not yet late.

**Desktop**

![Data table without the skills, left, and with them, right](examples/comparison/invoices/desktop.png)

**Phone**

![Data table without the skills, left, and with them, right](examples/comparison/invoices/phone.png)

[Full pages](examples/comparison/README.md#data-table)

### Checkout

Crumb, a bakery that delivers. Skills: `ui-ux-craft`, `microinteractions`, `dont-make-me-think`.

On a phone the total stays in view in a slim bar and the form starts sooner. The page without the skills is warmer and shows the basket better. The gaps between fields are uneven in the version with the skills; the rule behind that has since been corrected.

**Desktop**

![Checkout without the skills, left, and with them, right](examples/comparison/checkout/desktop.png)

**Phone**

![Checkout without the skills, left, and with them, right](examples/comparison/checkout/phone.png)

[Full pages](examples/comparison/README.md#checkout)

### Paywall

Driftwell, sleep sounds. Skills: `conversion-psychology`, `ui-ux-craft`, `refactoring-ui`.

Free and Plus are drawn as two nights, so the difference reads without the table. The saving is in money, and there is a plain way to keep the free version.

**Desktop**

![Paywall without the skills, left, and with them, right](examples/comparison/paywall/desktop.png)

**Phone**

![Paywall without the skills, left, and with them, right](examples/comparison/paywall/phone.png)

[Full pages](examples/comparison/README.md#paywall)

[Prompts, HTML files and how to reproduce](examples/comparison/README.md)

## Install

```bash
# try it for one session
git clone https://github.com/mihirjoshi21/ui-craft-skills
claude --plugin-dir ./ui-craft-skills

# or install it, inside Claude Code
/plugin marketplace add mihirjoshi21/ui-craft-skills
/plugin install ui-craft-skills@ui-craft
```

Then ask normally ("review this paywall", "polish this screen"), or call a skill by name.

## Scripts

| Script | Platforms | Does |
|---|---|---|
| `ui_lint.py` | web, Flutter, SwiftUI, Compose, RN | 41 static rules: accessibility, forms, motion, colour, type, spacing, copy, generic-AI tells |
| `state_matrix.py` | same | Evidence of ten states for each screen that loads data |
| `render_audit.mjs` | web | Measures the page in Chrome: overflow, contrast, tap targets, focus, corners, layout shift |
| `screen_balance.py` | any screenshot | 60/30/10, blur test, empty space |
| `tokens.py` | CSS, Dart, Swift, JSON | Light and dark tokens from one brand colour, contrast-checked |
| `contrast.py` | any | WCAG check with the nearest passing colour |
| `offer_audit.py` | any source or text | Paywall score out of 10 and trust problems |
| `accent.py` | any | Accent candidates; repairs grey gradients |

Python 3.9+ with no packages. `render_audit.mjs` needs Node 22+ and Chrome. Nothing is sent anywhere, and nothing in your project is modified.

In CI: `python3 skills/ui-ux-craft/scripts/ui_lint.py src --max-warnings 20`

The web rules are the deepest. SwiftUI, Compose and React Native have a smaller set. Lint reads source with patterns, not a compiler, so expect an occasional miss or false alarm; suppress with `ui-lint-ignore rule-id`.

## Motion

`skills/ui-ux-craft/assets` has working code for six details: button press, pull to refresh, rolling number, drag to reorder, card expand and success tick. To see the web version:

```bash
python3 -m http.server 8000   # then open http://localhost:8000/examples/demo.html
```

## Test

```bash
python3 tests/test_all.py
```

`tests/motion_test.dart` is run by copying it into a Flutter package.

## About the rules

They are distilled from widely shared design advice, well-known books and platform guidelines, written in our own words. Where advice conflicts, [`judgement.md`](skills/ui-ux-craft/references/judgement.md) records the default used here and why. Millisecond and pixel values are starting points, not laws; the WCAG thresholds are the exception. The nine book- and guideline-inspired skills are not affiliated with or endorsed by their authors or publishers.

## Licence

MIT.
