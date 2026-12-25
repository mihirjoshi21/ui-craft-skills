# Visual system

Start with `scripts/tokens.py '#brand'`. Values below are what it emits or what the audits check.

## Hierarchy

- One loud element per screen or card. Everything else supports it.
- If two things differ, make it obvious: at least 1.5x for heading over body, 15 lightness points between greys, 2x between gaps. Under 10% looks like an error.
- Put the key message in the first two lines and the first two words of a heading; people scan in an F.
- Leave 30-50% of the screen empty. Short of room? Remove something before shrinking gaps.

## Colour

- **60/30/10.** Neutral background, a shade of it for cards and bars, accent for what you want tapped. Accent on 3 elements at most.
- **Blur test.** Blur the screen: a few calm zones and one bright spot. `scripts/screen_balance.py` measures it.
- Tint greys 2-4% toward the brand hue. 9-11 steps, evenly spaced in OKLCH lightness.
- Keep one hue across all shades of a colour. Mix in OKLCH, including gradients (`in oklch`).
- Four status meanings: success, warning, danger, neutral. 12% tint behind, darker text, plus an icon; never colour alone. Red is for destruction and errors only.
- Use alpha borders over photos and coloured surfaces, solid greys for text.
- Contrast: 4.5:1 text (placeholders too), 3:1 for large text, icons, input borders and focus rings.

## Dark mode

- Near-black, not pure black. Higher surfaces are lighter; shadows do nothing here.
- Primary text around 87% white, secondary about 60%, but check the ratio.
- Lighten and slightly desaturate the accent. Dim photos to 82-90%.
- Hairline of white at about 8%. A soft glow only on the one action.
- Set the theme before first paint so it does not flash.

## Type

- One ratio (1.25 for product, up to 1.5 for marketing), 4-5 sizes per screen, two weights (400 and 600).
- Body 16 px or more on phones. Line height 1.5 body, 1.1-1.2 headings. Tracking -2% above 24 px, +5% on small capitals.
- 45-75 characters per line: `max-width: 65ch`. Left-aligned, never justified.
- `font-variant-numeric: tabular-nums` for prices, tables and timers. Numbers right, text left.
- `text-wrap: balance` for headings, `pretty` for paragraphs. Curly quotes.
- Pick a face from the product's world, load it for real, check its digits.

## Space

- 4 8 12 16 24 32 48. Three values per screen are enough.
- Space between groups is at least twice the space inside. Label 8 px from its field, 24 from the one above. More space above a heading than below.
- More padding at the sides than top and bottom.
- Prefer space, then a surface change, then one hairline. One divider level at a time. Inputs keep their border.

## Alignment

- One main left edge, 2-3 in total. Two edges 1-4 px apart are a mistake.
- Align by eye: a play icon sits slightly right, a circle is 1-3% taller than a square, a trailing arrow needs less padding.
- Split layouts one third to two thirds. Centre a single symmetrical object.

## Shape and depth

- **Inner radius = outer radius - padding** (24 - 8 = 16). With large padding, stop at half the outer radius.
- Radius grows with size: 6 chip, 8 field, 16 card, 24 sheet. Pills for one-line things. Zero on a side that touches the screen edge.
- One light from above. Two layers: 0 1px 2px plus 0 8px 24px, tinted, 8-10%. Blur is twice the drop: card 4, menu 12, dialog 24.
- On white use a border, on grey a shadow, inside a panel neither. Never a card in a card.

## Icons and images

- One set, one size, stroke as heavy as the label beside it. Few shapes at 24 px.
- Rows of logos match by area, not height.
- Text on a photo needs an eased scrim; check the brightest spot.
- Reserve every image's space with an aspect ratio.

## Composition

- Place the subject, horizon or dividing line on a third rather than the middle. A face or product looks into the open two thirds. One symmetrical object can sit in the centre. A convention, not a law.
- Over busy content, a blurred translucent bar keeps context; add a tint so labels hold 4.5:1, and a solid fallback for reduced transparency.
- A physical-looking card: base gradient in one hue, a pattern near 8%, few aligned items, a 1 px light edge, two shadows. A moving glare only if it follows tilt or pointer.
