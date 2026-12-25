# Where the advice conflicts, and what to do

Popular design advice disagrees in places. These are the defaults used here.

| Topic | Claims | Default |
|---|---|---|
| Press scale | 0.95 or 0.97 | 0.95 for small buttons, 0.97 for wide ones and cards |
| Stagger | 40 to 100 ms | 50 ms for lists; 100 ms for digits and small sets |
| Submit button | Disable until valid, or keep live | Keep live and reveal errors; disable only while sending |
| Type ratio | 1.25 or 1.5 | 1.25 product, larger for marketing pages |
| Golden ratio | Use for everything | Optional; the 4 px grid wins because it survives handoff |
| Body size | 16 px, or 13 px in dense tools | 16 on phones and for reading; 13-14 only in desktop pro tools |
| Tooltip delay | 300 to 600 ms | 400 ms, none for the next in a row |
| Toast place | Top or bottom on phones | Bottom above the main action; top if the keyboard is usually open |
| Toast errors | Red toast, or never | Passing failure with retry can be a toast; blocking errors go inline |
| Leaving motion | ease-in or ease-out | ease-out and shorter |
| Skeletons | Always, or only over 300 ms | Only over 300 ms and only when the layout is known |
| Status by left border | Recommended, or a slop tell | Icon plus word; a border is optional |
| Decoy pricing | A persuasion principle, or a dark pattern | Do not add a plan nobody should buy |

## Treat numbers as defaults

- Pixel and millisecond values are starting points that make work consistent. A project's design system wins.
- Percentages quoted in design talks and posts (conversion lifts, "40% fewer clicks") were not checked. Do not repeat them as fact to a user or a client.
- Accessibility thresholds are different: 4.5:1, 3:1 and the 24 px minimum target come from WCAG and are not matters of taste.
