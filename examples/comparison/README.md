# How the comparisons were made

For each brief: two fresh Claude Code sessions, same model (`claude-opus-5-6`), same prompt, one run each. Both had file and script tools; personal settings and other plugins were off. The HTML is exactly what the sessions wrote. All four briefs that were run are shown.

The second session's prompt ended with "Use the ... skills, and run their checks before you finish."

All products are made up. No form or payment is connected to anything.

## Reading the numbers

- Lint and text-size counts give the same result every time.
- Layout shift varies between runs. Both versions of the invoices page went over the 0.1 limit in at least one run.
- The offer score uses the rendered text, and only makes sense for the landing page and paywall.
- While making these, two checks wrongly marked down the paywall made without the skills. The scripts were fixed and all eight pages measured again.

## Reproduce

From the repository root, with `<case>` as `landing`, `invoices`, `checkout` or `paywall`:

```bash
for p in without with; do
  f=examples/comparison/<case>/$p-skills.html
  python3 skills/ui-ux-craft/scripts/ui_lint.py $f
  node skills/ui-ux-craft/scripts/render_audit.mjs $f --wait 3000 --text /tmp/$p.txt
  python3 skills/conversion-psychology/scripts/offer_audit.py /tmp/$p.txt
done
```

## Landing page

Skills named in the second prompt: `ui-ux-craft`, `conversion-psychology`, `art-direction`

> Create a landing page as a single self-contained file, index.html, in the current directory. Product: Tidewater, a booking app for small boat-hire businesses (rowing boats, kayaks, day boats). It takes bookings online, blocks boats out when the tide or wind is unsafe, and collects deposits. Plans: Harbour, $19 a month for up to 5 boats; Marina, $49 a month for up to 25 boats; both have a 14-day free trial. Include a hero, how it works, pricing and a sign-up form with email and number of boats. Plain HTML, CSS and JavaScript, no external files. It must work on phones and desktop.

[HTML without](landing/without-skills.html) · [HTML with](landing/with-skills.html)

<details><summary>Full desktop pages</summary>

![Landing page, full desktop pages](landing/desktop-full.png)

</details>

<details><summary>Full phone pages</summary>

![Landing page, full phone pages](landing/phone-full.png)

</details>

## Data table

Skills named in the second prompt: `ui-ux-craft`, `design-of-everyday-things`

> Create this as a single self-contained file, index.html, in the current directory. Plain HTML, CSS and JavaScript, no external files. It must work on phones and desktop. An invoices screen for Ledgerly, an invoicing app for freelancers. Load 24 sample invoices from a simulated request that takes a moment and can fail. Show client, invoice number, issue date, due date, amount and status (paid, due, overdue, draft). Include totals, search, a status filter, sorting, selecting several invoices, and deleting one.

[HTML without](invoices/without-skills.html) · [HTML with](invoices/with-skills.html)

<details><summary>Full desktop pages</summary>

![Data table, full desktop pages](invoices/desktop-full.png)

</details>

<details><summary>Full phone pages</summary>

![Data table, full phone pages](invoices/phone-full.png)

</details>

## Checkout

Skills named in the second prompt: `ui-ux-craft`, `microinteractions`, `dont-make-me-think`

> Create this as a single self-contained file, index.html, in the current directory. Plain HTML, CSS and JavaScript, no external files. It must work on phones and desktop. A one-page checkout for Crumb, a neighbourhood bakery that delivers. The basket has 2 sourdough loaves at $7 each and 1 box of cinnamon buns at $14; delivery is $4. Collect contact details, address, a delivery slot and card payment. Simulate the payment, which takes a moment and can be declined, and show the order confirmation. Use no real payment service.

[HTML without](checkout/without-skills.html) · [HTML with](checkout/with-skills.html)

<details><summary>Full desktop pages</summary>

![Checkout, full desktop pages](checkout/desktop-full.png)

</details>

<details><summary>Full phone pages</summary>

![Checkout, full phone pages](checkout/phone-full.png)

</details>

## Paywall

Skills named in the second prompt: `conversion-psychology`, `ui-ux-craft`, `refactoring-ui`

> Create this as a single self-contained file, index.html, in the current directory. Plain HTML, CSS and JavaScript, no external files. It must work on phones and desktop. A subscription screen for Driftwell, a sleep-sounds app. The free version has 5 sounds and a 30-minute timer. Driftwell Plus has 80 sounds, mixing, offline play and an all-night timer. It costs $6.99 a month or $39.99 a year, and the yearly plan has a 7-day free trial. We email a reminder 2 days before the trial ends, and people can cancel any time in the app settings. We have no reviews yet. Include the plan choice, restore purchases, a way to close, and a simulated purchase that can fail.

[HTML without](paywall/without-skills.html) · [HTML with](paywall/with-skills.html)

<details><summary>Full desktop pages</summary>

![Paywall, full desktop pages](paywall/desktop-full.png)

</details>

<details><summary>Full phone pages</summary>

![Paywall, full phone pages](paywall/phone-full.png)

</details>
