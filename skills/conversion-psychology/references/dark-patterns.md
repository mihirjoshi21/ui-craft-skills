# Patterns to refuse, and what to do instead

`offer_audit.py` detects some of these in source. The rest need a person to walk the flow.

| Pattern | Looks like | Instead | Script |
|---|---|---|---|
| Drip pricing | Fee appears at the last step | Full price from the start | partly |
| Fake urgency | Timer restarts on reload | Real stored deadline, or none | yes |
| Fake scarcity | Random "3 left" | Real stock | yes |
| Fake activity | "24 people viewing" | Real count or nothing | yes |
| Sneak into basket | Insurance pre-ticked | Unticked, one clear offer | yes |
| Confirm-shaming | "No, I hate saving money" | "No thanks" | yes |
| Misdirection | Decline is grey 10 px text | Both options readable | contrast check |
| Roach motel | Join online, cancel by phone | Same steps both ways | partly |
| Trial trap | Silent charge | Amount, date, reminder | yes |
| Invented proof | Stock-photo reviews | Real, linked, or omit | no |
| Disguised ad | Ad styled as a result | Label it | no |
| Nagging | Same prompt each launch | Ask once, respect no | no |
| Decoy plan | A plan made to lose | Plans people buy | no |
| False "was" price | Reference never charged | Real prior price; local rules apply | no |

If a user asks for one of these, say what it is, name the risk (refunds, reviews, store rejection, regulators) and build the honest version.
