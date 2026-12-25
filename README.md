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

Same model, same prompt, one run each, output unedited. The only difference is the skills.

![The same landing page made without the skills, left, and with them, right](examples/comparison/desktop.png)

| Measured by the scripts in this repo | Without | With |
|---|---|---|
| Lint warnings | 2 | 0 |
| Text sizes on the desktop page | 11 | 7 |
| Text sizes too close to tell apart (desktop) | 4 pairs | 0 |
| Rendered-page warnings | 4 | 2 |
| Rendered-page errors | 0 | 0 |
| Offer score | 4/10 | 4/10 |
| Time to make | 2 min 10 s | 5 min 54 s |

The page without the skills is already decent, because the model is. With them, the main sign-up buttons get a colour of their own, the tide curve becomes the layout instead of a chart in a box, prices lead the pricing section, and the text settles into fewer sizes. That session also tested its page in Chrome before finishing.

The offer score stayed at 4/10 on purpose: the skill will not invent reviews, refund terms or a cancellation policy, so it listed them as facts the owner needs to supply. This is one example, not a benchmark.

[Full pages, phone view, prompts and how to reproduce](examples/comparison/README.md)

<details><summary>Full desktop pages</summary>

![Full desktop pages side by side](examples/comparison/desktop-full.png)

</details>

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
