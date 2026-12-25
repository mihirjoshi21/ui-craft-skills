---
name: conversion-psychology
description: Improve paywalls, pricing pages, onboarding, landing pages and app store screenshots with product psychology, without dark patterns. Use when writing or reviewing a paywall, subscription screen, free trial, upgrade prompt, pricing table, call to action or store listing; when asked why users do not convert or finish onboarding; when choosing persuasion principles; or when checking a flow for manipulative design.
---

# Conversion psychology

Help people make a decision they will still be happy with next month. For layout, states and accessibility use the `ui-ux-craft` skill if it is installed.

## Workflow

1. **Find the decision.** What is offered, to whom, at which moment, and what have they already experienced?
2. **Find the real blocker** before choosing a tactic: unclear value, wrong moment, price, trust, effort or missing feature. Look at funnel data, reviews and support messages if available. If there is no evidence, say it is a guess.
3. **Score the screen.** `python3 scripts/offer_audit.py <files>` (path relative to this skill; include localised strings). If JavaScript writes the page's text, score the rendered text: `render_audit.mjs <url> --text page.txt` in `ui-ux-craft`.
4. **Fix trust problems first**, then climb the ladder in `references/paywall.md`.
5. **Use two or three principles** from `references/principles.md` that match the blocker. More looks like pressure.
6. **Write the copy** with facts supplied by the user. Leave `[real rating]` style gaps; never invent one.
7. **Propose one test**: change, audience, main metric, and a guardrail such as refunds, cancellations or complaints.

## The score

The score counts evidence on five rungs. It is a checklist, not a forecast: 10/10 can still fail with a weak product. A trust problem matters more than any score.

## Hard rules

- No fake urgency, stock, viewers, reviews, discounts or "was" prices.
- Full price, renewal and trial end beside the button. Reminder before a trial ends, and actually sent.
- Leaving is as easy as joining. Extras start unticked. "No thanks" is neutral.
- Do not target children, or people in distress, with pressure.
- Store and consumer law differs by country. Flag risks and suggest a legal check; do not declare compliance.

## References

- `references/paywall.md`: ladder, timing, trial, copy templates
- `references/principles.md`: 20 principles, when each helps and how each goes wrong
- `references/dark-patterns.md`: 14 patterns and honest replacements
- `references/store-and-launch.md`: store screenshots, landing page, launch risks, marketing formats
