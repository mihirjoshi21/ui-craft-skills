# States and perceived speed

## The ten states

Design all ten, or record why one cannot occur. `scripts/state_matrix.py` lists the gaps.

| State | The screen must |
|---|---|
| Empty | Say what belongs here and give one button to start. First run, cleared, filtered out and failed are four different messages |
| Loading | Keep the layout and show progress (see below) |
| Error | Say what failed and how to fix it, next to where it failed, with retry |
| No internet | Show cached content, say it is offline, queue safe actions |
| Slow network | After about 3 s show progress or "still working"; never a frozen spinner |
| No results | Echo the query, offer alternatives and one tap to clear filters |
| Permission denied | Say who can grant access and give a way back |
| Session expired | Save the draft first, sign in, return to the same place |
| Form validation | Mark the field itself, keep the input |
| Success | Name what happened, then offer the next step |

## Choose the loading treatment

| Situation | Use |
|---|---|
| Under 300 ms | Nothing; a flash reads as a bug |
| Known layout | Skeleton in the real shape, shimmer left to right |
| Unknown, short, small | Spinner inside the control that was pressed |
| Over 3 s and measurable | Progress with percent or time left |
| Long search or AI work | Show the work: sites checked, steps done |
| Safe, reversible action | Optimistic update |

## Six ways to feel fast

1. **Show the result first.** Update in one frame, send in the background, roll back with a reason if it fails. Never for payments, transfers or anything that cannot be undone.
2. **Show the shape first.** Skeletons fill their exact slots, so nothing jumps.
3. **Show something.** A 1 KB blurred preview while the image loads.
4. **Save speed for the end.** Accelerate a progress bar as it nears done. Keep it honest: it must never sit at 99% or claim false progress.
5. **Start early.** Upload while the caption is typed; prefetch the next likely screen (respect data saver).
6. **Show the work.** A live count beats a spinner, if the count is real.

## Errors

- Severity picks the surface: inline for a field, toast for something passing, banner for a degraded service, dialog only when nothing else can continue.
- Write: what happened, then the fix. "That email is taken. Log in instead?"
- A failed upload keeps the file and retries in place. One failure never blocks the others.

## Toasts

- At least 4 s, plus 1 s per 10 words; pause on hover and when the tab is hidden.
- With undo, 5-10 s. Errors that block the user are not toasts.
- One position for the app: bottom right on desktop, clear of the main action on a phone. Three at most. Merge repeats.
- `role="status"` so a screen reader hears it without losing focus.

## Undo, confirm, or type the name

| Damage | Protection |
|---|---|
| Reversible | Do it now, offer undo |
| Hard to reverse | Dialog naming the action: Delete project / Keep project |
| Irreversible, wide | Type the name, or hold to confirm, or a cool-down period |

Keep destructive actions away from the confirm position, last on the page, and the only red thing there.

## Submitting

Guard the handler, not just the button: one intent, one request, with an idempotency key. Keep the width, show a spinner, report busy, re-enable when the request settles.

## Autosave and position

Show saving, saved and failed. On a conflict, compare; never overwrite silently. Restore scroll position on back, offset by sticky headers. Put page, filters and tab in the URL.

## Layers and CSS state

- `z-index` compares only inside one stacking context. If something hides behind another, find the parent that made the context before raising numbers. `isolation: isolate` keeps a component's layers to itself; `<dialog>` and the popover API use the top layer and avoid the problem.
- `:has()` can style a parent from its child without script: a plan card from its checked radio, a field from `:user-invalid`, the page from an open dialog. It changes looks only. Keep `aria-invalid`, focus and submit logic in code.
- A purchase is confirmed by the server, never by the interface. Validate in the browser for speed and again on the server for safety.
- To feel instant on repeat visits, show the last results at once, mark them as refreshing, and replace in place.
