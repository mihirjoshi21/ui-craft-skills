# How the comparison was made

Two fresh Claude Code sessions, same model (`claude-opus-5-6`), same prompt, one run each, output unedited. Both had file and script tools; personal settings and other plugins were off.

**Prompt, both runs**

> Create a landing page as a single self-contained file, index.html, in the current directory. Product: Tidewater, a booking app for small boat-hire businesses (rowing boats, kayaks, day boats). It takes bookings online, blocks boats out when the tide or wind is unsafe, and collects deposits. Plans: Harbour, $19 a month for up to 5 boats; Marina, $49 a month for up to 25 boats; both have a 14-day free trial. Include a hero, how it works, pricing and a sign-up form with email and number of boats. Plain HTML, CSS and JavaScript, no external files. It must work on phones and desktop.

**Added for the second run**

> Use the ui-ux-craft, conversion-psychology and art-direction skills, and run their checks before you finish.

Tidewater is a made-up product. Each page's sign-up form is not connected to anything.

Reproduce the measurements from the repository root:

```bash
for p in without with; do
  python3 skills/ui-ux-craft/scripts/ui_lint.py examples/comparison/$p-skills.html
  node skills/ui-ux-craft/scripts/render_audit.mjs examples/comparison/$p-skills.html
  python3 skills/conversion-psychology/scripts/offer_audit.py examples/comparison/$p-skills.html
done
```

![Full desktop pages](desktop-full.png)
![Full phone pages](phone-full.png)
