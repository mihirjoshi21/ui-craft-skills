---
name: apple-hig-review
description: 'Review an iOS, iPadOS or macOS interface, including Flutter and React Native apps on Apple devices, for platform fit with a lens based on Apple''s Human Interface Guidelines. Use when the user mentions the HIG, says an app does not feel native, or is preparing an App Store submission.'
---

# Apple Human Interface Guidelines

An original checklist inspired by the well-known work of the same name. It is not an extract, a summary or a substitute for the source, and is not endorsed by its authors.

Scripts named below are in `../ui-ux-craft/scripts/`, relative to this skill. If that skill is not installed, do the check by eye and say so.

The guidelines change with each OS release. For an exact value or a new component, check developer.apple.com/design/human-interface-guidelines and say which version you used.

## Look for

1. **Navigation.** Tab bar for top-level places, not actions. Push for depth, sheet for a self-contained task. Edge swipe back works.
2. **Controls.** System component first. A custom one must match its behaviour, not only its look.
3. **Touch.** 44 x 44 pt targets, clear of the home indicator and corners.
4. **Type.** Text styles with Dynamic Type; the layout survives the largest accessibility size.
5. **Colour.** Semantic system colours, light and dark, increased contrast.
6. **Layout.** Safe areas, rotation, iPad split view, keyboard never covers the active field.
7. **Symbols.** One symbol family, weight matched to nearby text, usual meaning.
8. **Feedback.** Standard haptics for their standard meaning. Reduce Motion and Reduce Transparency respected.
9. **Permission.** Asked at the moment of use with a truthful reason; the app still works after a refusal.
10. **Assistive technology.** VoiceOver order, names, values and actions.
11. **Account and purchase.** Account deletion, restore purchases and clear terms are present. Check current App Review rules.

## Measure

`ui_lint.py <src>` covers SwiftUI, Flutter and React Native basics. `screen_balance.py <screenshot>` works on simulator captures. Dynamic Type and VoiceOver need a device or simulator: say if they were not tested.

## Output

Group findings: breaks platform behaviour, blocks some users, feels foreign, polish.

## Rules

An audit does not change files. If asked to fix, make the smallest change, keep the project's design system, and re-run the check. Mark each finding as measured or judged. Report ten findings at most, worst first, and name one thing that already works.
