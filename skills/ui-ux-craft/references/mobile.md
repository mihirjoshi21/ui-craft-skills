# Mobile, native and web

## Both

- Targets 44 pt (Apple) or 48 dp (Android), 8 px apart. WCAG 2.2 AA sets a floor of 24. Grow the hit area, not the icon.
- Main action in the lower third. First and last tab positions are the strongest.
- Respect safe areas. Nothing tappable under the home indicator or notch.
- Every gesture has a visible alternative. Hint a hidden one once, by moving the real content.
- Text scales with the system setting: test at 200%. Let rows grow, do not clip.
- Ask for a permission when the feature needs it, after one line of why. If refused, keep the feature visible with a link to settings.
- Haptics: light for a threshold or selection, success for a finished task, never on scroll.
- Test with one thumb, in sunlight, on a slow connection, on the smallest phone you support.

## Mobile web

| Do | Because |
|---|---|
| 16 px input text | iOS Safari zooms in below that |
| `min-height: 100dvh` (or `svh`) | `100vh` hides content under the browser bar |
| Hover styles inside `@media (hover: hover) and (pointer: fine)` | Taps leave hover stuck on |
| `inputmode`, `enterkeyhint`, `autocomplete`, `type=email` | Right keyboard, right return key, autofill |
| `type=text inputmode=numeric` for codes and cards | `type=number` drops zeros and adds steppers |
| `overscroll-behavior: contain` in sheets | Stops the page behind from scrolling |
| `touch-action: manipulation` on buttons | No double-tap zoom on fast taps |
| Replace the tap highlight with an `:active` style | Feedback that belongs to your design |
| `env(safe-area-inset-bottom)` on sticky bars | Clears the home indicator |
| `scroll-snap` for carousels, next card peeking a third | Shows there is more |

## Flutter

- `IconButton(tooltip:)` gives name and target. Wrap small custom controls in a 48 px box.
- `FutureBuilder` and `StreamBuilder` need `hasError`, loading and empty branches.
- `Image.network` needs `errorBuilder`; add `frameBuilder` or a placeholder.
- Check `MediaQuery.disableAnimationsOf(context)`. Prefer `Curves.easeOutCubic`; `Curves.easeIn` feels late.
- Colours from `Theme.of(context).colorScheme`, sizes from the text theme.
- `FontFeature.tabularFigures()` for numbers that change.

## SwiftUI

- `.accessibilityLabel` on icon buttons, `.contentShape(Rectangle())` with a 44 pt frame.
- Text styles over fixed sizes, so Dynamic Type works. `.monospacedDigit()` for changing numbers.
- `AsyncImage` with a phase closure that handles failure. `ContentUnavailableView` for empty and no-results.
- `@Environment(\.accessibilityReduceMotion)`. `.contentTransition(.numericText())` for rolling numbers, `.sensoryFeedback` for haptics.

## Compose

- `IconButton` is 48 dp already; `Modifier.minimumInteractiveComponentSize()` for custom ones.
- `contentDescription` on meaningful icons, null only on decorative ones beside text.
- `AsyncImage(error =)`. Springs over long tweens. Check the system animator scale.

## React Native

- `Pressable` with `hitSlop`, `accessibilityRole` and `accessibilityLabel`.
- `keyboardType`, `textContentType` and `autoComplete` on every identity field.
- `AccessibilityInfo.isReduceMotionEnabled()`. Run animation on the native thread.
