---
name: art-direction
description: Give a landing page, poster, hero, app screen or image prompt a specific visual direction, and choose an accent colour that works. Use when asked to make something look distinctive, less AI-generated, more like a named style (Swiss, brutalist, ethereal, retro-futurist, duotone), to pick or fix a palette or accent, to repair a muddy gradient, or to write prompts for visual references and variations.
---

# Art direction

Choose a look that belongs to the product, then hold it together. For usability, states and accessibility use the `ui-ux-craft` skill if it is installed.

## Workflow

1. **Collect the world.** List five physical things from the product: a material, a place, a tool, a light, a document. A flight app has runway numerals and dawn sky; a bakery has flour, paper and crust.
2. **Pick one idea** and say it in a sentence: "A departure board at 5 am".
3. **Combine two sources**: shape and layout from one style, material and light from another. See `references/styles.md`.
4. **Set two quiet colours, then one accent.** `python3 scripts/accent.py pair '#bg' '#second'`. Take the hue from the product if it has one.
5. **Choose the focus.** One element is largest or brightest. Everything else gives way.
6. **Make three directions that differ in structure**, not just colour. Show them, let the user pick, refine one.
7. **Check** at thumbnail size, in grey, and against real content. Then run the `ui-ux-craft` checks if it is an interface.

## Accent rules

- One accent, about 10% of the area, used big and once rather than small and often.
- Put it on what is being sold or tapped.
- Bright on a dark page, deep on a light one.
- If two colours fight, lower the chroma of one. Do not add a third.
- Muddy gradient: `python3 scripts/accent.py gradient '#a' '#b'`.

## Limits

- Style never costs readability: body text stays 4.5:1 and buttons look like buttons.
- Take cues from a period or movement, not a living artist's signature work or another brand's identity.
- Check the licence of every font, photo and texture.
- Name placeholder images and copy as placeholders.
