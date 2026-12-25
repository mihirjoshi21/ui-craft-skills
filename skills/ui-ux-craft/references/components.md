# Components

Each line is a requirement to check, not a style idea.

**Button.** 48 px tall (44 minimum), 24 px sides, 16-17 px semibold, sentence case, verb plus object. One filled button per view. Never wraps. Label 4.5:1, edge 3:1.

**Disabled button.** Prefer a live button that validates and moves focus to the first problem. If it must be disabled, say why in visible text.

**Text field.** Visible label above; placeholder is an example. 44-56 px tall, 16 px text, 2 px focus ring. Correct type, inputmode and autocomplete. Style autofill. Six states: default, focus, error, success, disabled, loading.

**Validation.** On blur first; live once a field has failed, clearing as soon as it is fixed. Message under the field with an icon. Hint and error share one line, and every field keeps the same gap below it whether or not it has one: if only some fields reserve a line, the labels drift toward the wrong field. On submit, summary at the top linking to each field.

**Password.** Rules visible while typing, strength from length, show toggle, paste allowed, offer a generated one.

**One-time code.** One value across six boxes. Paste fills all, backspace steps back, `one-time-code`, resend after 30 s.

**Card number.** Group as typed, show the brand from the first digits, keep the caret in place, accept dashes, store raw digits.

**Checkbox, switch, radio.** A switch acts now; a checkbox waits for save; radio for up to 5 visible options, then a select. The whole row is the target. A parent checkbox has a mixed state.

**Select.** 44 px trigger, flips at the edge, full keyboard support, search past 10 items, virtualise past 100.

**Date picker.** Presets first, typed input allowed, range preview, two months on desktop, full-screen sheet on phones.

**Slider.** 4 px line, 44 px hit area, filled track, value shown, snapping, arrow keys.

**Search.** Magnifier left, placeholder names what can be found, shortcut on the right, results after 150-200 ms, matches highlighted, recent searches when empty. Escape clears, then closes.

**Command palette.** Loud input, first result selected, grouped (recent, actions, pages), shortcuts on the row, opens in 150 ms. Never the only way to reach something.

**Table.** Text left, numbers right, hairlines, no zebra on narrow tables. Rows 40/48/56. Pin the header and first column. Dash for missing. Row actions on hover and focus, menu on touch. Sort arrow on the active column only.

**Table on a phone.** Two-line rows: name left, amount right, status and date below. Base the switch on the container's width. Details open in place or in a sheet.

**Bulk actions.** Header checkbox has three states; say the real count ("Select all 247 matching"); selection survives paging; undo after.

**Pagination.** Numbers to jump, load more for control, infinite for feeds (keep the footer reachable). Cursor-based. First and last always visible.

**Tabs.** Reserve bold width, scroll sideways with a faded edge, arrow keys. Five or more on a phone become a sheet.

**Navigation.** Phone: 3-5 bottom tabs. Desktop: sidebar. Hamburger for secondary items only. Breadcrumbs past two levels.

**Modal, sheet, drawer.** Need the page behind? Sheet (phone) or drawer (desktop, 320 px to 40%). Need a full stop? Modal. Trap focus, Escape closes, focus returns. Never stack them.

**Menu.** Flip at edges, group by intent, delete last, tolerate a diagonal path to submenus, type-ahead. Long press opens the same actions.

**Tooltip.** Opens after 400 ms, next one at once, closes on Escape. Label and shortcut only, 240 px wide. Nothing essential, since touch has no hover.

**Toast.** See `states.md`.

**Badge.** Count or dot, never both; cap 99+; clears when seen; only for things that need a decision.

**Status pill.** 20-22 px, icon plus state word (Paid, not Pay).

**Avatar.** Photo, then two initials on a colour hashed from the name. Circles for people, rounded squares for teams. Overlap 30%, then +N.

**Card.** One subject, one destination, whole surface clickable. Two buttons means it is a panel. One image ratio across the grid.

**Upload.** Zone reacts on drag over, shows percent and time left, thumbnail and size, retry per file.

**Drag and drop.** Lift, cursor change and drop preview; undo; a keyboard route.

**Kanban.** Placeholder is card-sized, limit in the header, collapse done columns.

**Tree.** Guide lines, rotating chevron, arrow keys, lazy children, opens when hovered during a drag.

**Resizable panel.** 1 px line, 12 px grab area, minimum and maximum, snap closed, remember the width.

**Inline edit.** Nothing moves when it becomes an input; Enter saves, Escape cancels; keep the draft on failure.

**Rating.** Hover previews, click commits, show the true fraction.

**Filters.** Chips change count at once, clear all, active ones stay visible.

**Long content.** `min-width: 0` on the shrinking flex child, `overflow-wrap: anywhere` for URLs, truncate file names in the middle, clamp card titles to two lines.

**Multi-step form.** Past about eight fields, split by topic (contact, delivery, payment, review), not by count. Name the steps and show position. Validate each step before the next. Back, refresh and return keep every answer. End with an editable review.

**Copy to clipboard.** Show the tick only after the write succeeds. Copy the raw value, not styled text. Announce "Copied". On an insecure origin or a refused permission, select the text and say how to copy it.

**AI prompt box.** Quiet when idle; send wakes with the first character; grows upward while the toolbar stays still; files attach inline with progress; send becomes stop during the answer; the draft survives a failure.

**Numbers.** Tabular figures, aligned on the decimal, currency in the header or lighter than the amount. Abbreviate (1.2K) only where the exact value is one step away. Format with `Intl.NumberFormat` or the platform equivalent. Recent times relative, older ones as dates, exact time on focus or tap.

**Notification surface.** Toast: passing news. Banner: an ongoing condition, stays until resolved or dismissed. Modal: nothing can continue without a decision. Badge: waiting, not urgent. Choose by severity, not habit; the same event never uses two.

**New document.** Put the cursor in the title, one pale hint for the main shortcut, a few templates that vanish once typing starts. No empty toolbar to study.
