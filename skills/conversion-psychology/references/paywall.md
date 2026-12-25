# Paywall ladder

Each rung adds 2 points.

| Score | Add | Weak | Better |
|---|---|---|---|
| 0 | - | Feature list, price, small button | - |
| 2 | Outcome | "Unlimited exports" | "Send a client-ready invoice in two minutes" |
| 4 | Price anchor | "$60 a year" | "$5 a month, billed yearly at $60. Monthly is $9" |
| 6 | Social proof | "Loved by thousands" | "4.8 from [real count] ratings", one named result |
| 8 | Objections | Silence | "Cancel in two taps", "We remind you 2 days before", refund terms |
| 10 | Clear action | "Continue" | "Start my free week", large, repeated after long sections |

## Structure

1. Outcome headline, one line, specific to what they just did
2. Proof beside it
3. Three benefits, each a result
4. Plans: two or three, recommended one selected, saving in money
5. Terms in plain words: price, period, renewal date
6. One filled button, then restore purchases, terms and a visible close

## Timing

Show it after the first success or at the limit of the free plan, in context. Not before value, not on every launch. After a decline, wait for a new reason.

## Trial

- Show a simple timeline: today access, day 5 reminder, day 7 charge with amount.
- Let people cancel on day one and keep the remaining days.
- Measure paid after the first renewal, not trial starts.

## Platform

Use the store's localised price string, never a hard-coded one. Offer restore. Handle: products not loaded, purchase pending, cancelled, failed, already subscribed, offline. RevenueCat and StoreKit expose all of these.

## Ask for the reason

If someone cancels, one optional question. Offer pause or a cheaper plan once, then let them go.
