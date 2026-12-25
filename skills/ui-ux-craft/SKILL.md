---
name: ui-ux-craft
description: Design, build, polish or review user interfaces for web, Flutter, SwiftUI, Jetpack Compose and React Native, backed by scripts that measure the result. Use when creating or improving a screen, component, form, table, onboarding, dashboard or landing page; when choosing colours, type, spacing, shadows or dark mode; when adding motion or micro-interactions; when a UI feels slow, generic, cluttered or "AI-made"; when checking loading, empty and error states, contrast, tap targets or accessibility; or when asked for a UI or UX audit.
---

# UI/UX craft

Measure what can be measured, then use judgement for the rest. The project's own design system, components and platform conventions override every default here.

Script paths are relative to this skill's folder. Python 3.9+ standard library only; `render_audit.mjs` needs Node 22+ and Chrome.

## Build

1. **Frame it.** Who, on what device, doing which one task? Read the existing theme, components and two nearby screens. Reuse before adding.
2. **Tokens.** Use the project's. If there are none: `python3 scripts/tokens.py '#brand' --format css|dart|swift|json`.
3. **Structure in grey.** One main action, two or three groups, one left edge. No colour yet.
4. **List the states.** Walk the ten in `references/states.md`. Decide which apply before writing the happy path.
5. **Build** with real content, including long names, zero and failure.
6. **Add motion last**, only where it confirms something. Copy from `assets/motion.css`, `motion.js` or `motion.dart`.
7. **Check** (below), fix, look at screenshots yourself.

## Check

```bash
python3 scripts/ui_lint.py <src>                    # static, all platforms
python3 scripts/state_matrix.py <src>               # ten-state coverage
node scripts/render_audit.mjs <url|file> --out <dir>  # web: real layout, phone and desktop, light and dark
python3 scripts/screen_balance.py <screenshot.png>  # 60/30/10 and blur test, web or phone
python3 scripts/contrast.py '#fg' '#bg'             # one pair, with the nearest passing colour
```

- Fix every **error**. Fix or justify each **warn**. **info** is taste: consider it.
- `?` in the state matrix means no evidence found. Open the file before claiming the state is missing.
- A clean run does not mean good design. The scripts cannot see hierarchy, clarity or whether it solves the task.
- Suppress a deliberate exception with `ui-lint-ignore rule-id` and a reason. Never suppress to get a green run.
- If a check could not run, say so.

## Audit

Run the checks, open the screens, then report at most ten findings ordered by harm to the user:

`Severity | Where (file:line or screen) | What the user experiences | Smallest fix | Measured or judged`

Separate measured facts from opinion. Do not edit files during an audit unless asked.

## Read what the task needs

| Task | Reference |
|---|---|
| Animation, gestures, micro-interactions | `references/motion.md` |
| States, loading, errors, toasts, undo, feeling fast | `references/states.md` |
| Colour, dark mode, type, spacing, shape, depth | `references/visual.md` |
| A specific control | `references/components.md` |
| Checkout, chat, dashboard, settings and other flows | `references/patterns.md` |
| Phones, and Flutter / SwiftUI / Compose / RN notes | `references/mobile.md` |
| Onboarding, chat-style setup, AI agent screens | `references/onboarding-and-agents.md` |
| Looks generic or AI-made | `references/anti-slop.md` |
| Explaining a finding | `references/laws.md` |
| Critique from a named viewpoint | `references/lenses.md` |
| Two rules disagree, or a number is questioned | `references/judgement.md` |

## Non-negotiable

- Text 4.5:1; large text, icons and field borders 3:1. Visible keyboard focus.
- Targets 44 px on touch. Every icon button named. Colour never the only signal.
- Every request can fail: say what happened and offer a way on. Never lose typed input.
- Reversible gets undo; irreversible gets a specific confirmation.
- Reduced motion respected.
- No invented reviews, logos, users or numbers.
