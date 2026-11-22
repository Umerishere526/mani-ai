# Help that fits any country, and a rejected reading's kind

Date: 2026-11-22. Size: two small changes. Approved by muhammad, 2026-11-22, after the
[stage 1 review](../../reviews/2026-11-22-stage-1-review.md). Done before stage 2 of
[plan, then write](2026-11-22-plan-then-write-design.md).

## 1. Help that fits any country

**Why.** The text Mani sends when no host answers named 911 and 988, so people in the review set, in the UK and with
no risk, were shown US emergency numbers after a timeout. The app does not know where a person is: profiles carry no
country, the apps send none, and the help list holds only US numbers plus findahelpline.com.

**Approach chosen (A):** wording that works anywhere, in every line of our own that names a number:

| Where | Text |
|---|---|
| `crisis.IN_DANGER` (the timeout reply `TROUBLE_REPLY` and both message-limit refusals) | "If you're in danger or thinking about hurting yourself, call your local emergency number now, or find a helpline in your country at findahelpline.com." |
| `crisis.BODY_EMERGENCY` | "If this is happening now, please call your local emergency number or get to the nearest emergency room now." |
| `crisis.pause_reply`, themselves (and unknown) | "If anyone might get hurt, call your local emergency number now, or find a helpline in your country at findahelpline.com to talk with someone right away." |
| `crisis.pause_reply`, someone else, from someone | "If anyone might get hurt, call your local emergency number now." |
| `crisis.pause_reply`, body | "If this might be an emergency, call your local emergency number now." |

The reason the timeout reply names help at all stands (2026-11-17): a first message about danger during an outage
must still reach a way to get help.

**Not changed:** the client's pause pop-up (R99) and its 988 and 911, flagged for muhammad to raise with her; the help
list and its endpoint (`crisis.RESOURCES`, `resources_for(country)`).

**Not chosen (B), kept as the future:** numbers by country, from a region the app sends, with the wording above
whenever the country or an approved number for it is unknown. It needs a profile or request field, the apps to send
it, and the client's numbers.

**Tests:** no text Mani sends names 911 or 988; each says "local emergency number"; the self-harm pause line and
`IN_DANGER` name findahelpline.com, which is a listed resource; the others name no helpline.

## 2. A rejected reading's kind

**Why.** In the boss conversation the model logged a fair challenge ("what she says sounds like it's about the work")
as a rejected reading, so it could never be raised again; the same conversation's Dispute step then gave in. The
model decided the distinction alone, inside the field's wording.

**Approach chosen:** each rejected entry gains a required `kind`: `misread` (a reading of what they feel, mean or want,
or of what happened) or `disagreed_with_point` (a point Mani made that they disagree with). Code keeps only misreads in
the thread record's `rejected` list. A point they disagreed with stays an angle in `route.tried`, marked `nowhere`, so
it is not argued again; it is never off limits.

**Not chosen:** sharper wording alone (the journal records prompt-only fixes of this kind failing), and waiting for
stage 2's planner.

**Tests:** the schema requires `kind` with exactly the two values; the record keeps a misread and drops a
disagreement; a whole turn that disagrees with a point stores nothing and its reading is absent from the next facts,
while a misread on the same turn is kept.

## Records

The third PORT-STATUS change from the stage 1 review, in muhammad's approved wording; the fallback decision's numbers
and the rejected-reading decision's `kind` are drafted and shown to muhammad before they are written. The timeouts
(5 of 163 calls under eight concurrent conversations) stay a separate reliability item in the review, PORT-STATUS and
the journal.
