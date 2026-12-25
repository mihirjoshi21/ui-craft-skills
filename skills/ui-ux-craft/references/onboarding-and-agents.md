# Conversational onboarding and agent UI

## When to use a chat-style onboarding

Good when answers change what comes next, the user has something to import, or setup would be a long form. Poor when there are under four fixed fields, or the user already knows what to type: use a form.

## Pattern

1. **Offer the shortcut first.** The first field (an email, a link) becomes the first message. Import a file, connect an account or paste a link, and fill what you can.
2. **One question at a time**, specific to earlier answers. Say why you ask when it is not obvious.
3. **Give answers as chips** plus free text. Pick by tap, type only when needed.
4. **Pin the answers.** Each one collapses into a chip or row at the top that stays in view. Tapping it edits in place; only questions that depended on it are asked again. Show progress beside them and allow skipping.
5. **Confirm, then generate.** The pinned answers are the summary. Ask once, then create the output and show the steps as they finish. Editing an answer later offers to regenerate, and never silently overwrites the user's changes.
6. **End in the product with real content**, not at a "Finish" screen. A three-item checklist can carry the rest.
7. **Save as you go.** Closing the app must not lose answers. Keep a plain form as a fallback and for screen readers.

Build it as a state machine: questions, branches and required fields are data. The model may phrase a question or parse an answer; it does not decide what is required or skip consent.

## Agent UI

- Show what it is doing in plain steps, with a stop button. Text streams; the view follows only if the user is at the bottom.
- Separate suggested from done. Ask before anything that sends, spends, deletes or publishes, and show the exact content.
- Say what it does not know, and link sources to the claim they support.
- Offer edit, retry, undo and copy on results. Keep the prompt editable.
- Failures say which step failed and keep the finished ones.
- Use the right control: a date picker, table or map beats a paragraph.
- Announce finished messages politely to screen readers, not every token.

## First-run rules

- Reach the first useful result before asking for an account, where possible.
- Three coach marks at most, each tied to a real action. An empty state that teaches beats a tour.
- Ask one question per screen; count work already done in the progress bar only if it was really done.
