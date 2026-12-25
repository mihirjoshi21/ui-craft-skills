# Motion

Motion confirms what happened. If removing it loses no information, remove it.

## Timing

| Use | Duration | Curve |
|---|---|---|
| Press, hover, toggle feedback | start at once, finish in 60-150 ms | ease-out |
| Enter: menu, modal, sheet, toast | 200-300 ms | ease-out or a light spring |
| Leave | 150-200 ms, always faster than enter | ease-out |
| Card expand, shared element | about 350 ms | ease-out |
| Moving across the screen | 200-300 ms | ease-in-out |
| Attention: shake, bell, nudge | 500-800 ms, once | spring |
| List stagger | 40-70 ms per item, 8 items at most | ease-out |
| Digits, stars, speed-dial actions | 100 ms apart | ease-out |

The more often something is used, the less it moves. Nothing driven by arrow keys or a shortcut animates. Any motion can be interrupted and reversed from where it is.

## The six core details

Working code: `assets/motion.css` + `motion.js` (web), `assets/motion.dart` (Flutter).

1. **Button press.** Sink to 95% on touch down, not on release. Spring back.
2. **Pull to refresh.** The list moves 35% of finger travel. Haptic tick when armed. Release early and nothing loads. Keep the list scrollable while it loads.
3. **Rolling number.** Only changed digits roll, 100 ms apart, tabular figures. Never reset through zero.
4. **Drag to reorder.** Row lifts 5% with a shadow; the others slide to make room. The gap is the exact size of the row.
5. **Card expand.** 350 ms, fast then slow. The rest of the page does not jump.
6. **Success tick.** Circle first, then the tick, 470 ms in total.

## More interactions

| Element | Behaviour |
|---|---|
| Toggle | Knob stretches, overshoots, settles in 250 ms; flips before the server replies, rolls back on failure |
| Like | Fills on tap, small burst, count rolls; double tap the photo also works |
| Icon change | Morph one shape (play to pause 300 ms, search to close 400 ms); if you must swap, cross-fade with 2-4 px blur |
| Submit | Button shrinks into a spinner, then a tick, one shape; keep the slot width reserved |
| Copy | Icon to check at once, hold 2 s, return; announce "Copied" |
| Add to cart | Item flies on an arc, badge bumps, 500 ms |
| Menu, popover, tooltip | Grow from the trigger (set transform origin), start at 95% scale and 0 opacity, never 0 scale |
| Bottom sheet | Follows the finger, springs to peek, half or full; a quick flick closes it |
| Toast | Slides 64 px up; older ones step back in a stack of 3 |
| Tab indicator, page dots | Slides or stretches to the new place; never teleports |
| Accordion | Arrow turns 180 degrees, rows below slide |
| Row delete | Row leaves, list closes the gap; never a jump |
| Wrong password or code | Short shake, clear, refocus |
| Text field | Placeholder may float up into a label; ring fades in within 150 ms |
| Long press | Sinks for 400 ms, lifts 5%, rest dims |
| Slider | Thumb grows 40%, value bubble trails |
| Large title | Shrinks 34 to 18 px into the bar as you scroll |
| Photo viewer | Shrinks under the finger, flies back to its thumbnail |
| Typing dots | Three dots 100 ms apart, then the bubble opens |
| Card to page | View Transitions: same `view-transition-name` on both; unique names per item |

## Springs and gestures

- Damping ratio 0.8 gives about 1.5% overshoot. Bounce suits play and celebration, not a dense work tool.
- A flick keeps momentum. An edge stretches (about 86 px for a 200 px pull) and springs back.
- Swipe actions: a short pull reveals, a long pull commits on release. Constructive on one side, destructive on the other. Peek the first row once to teach it. Always offer undo.

## Never

- Animate width, height, top or left; use transform and opacity.
- `transition: all`, or ease-in on something the user is waiting for.
- Hover movement on the element that owns the hover area (it flickers); move a child.
- Loop anything without a reduced-motion alternative. Under reduced motion, keep the state change and drop the travel.
- Confetti for routine saves. Keep it for rare wins.
