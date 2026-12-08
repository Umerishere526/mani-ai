# Manasa sends the Phase 2 lookbook: revise the Spirit first, then build 15 onboarding screens

- **From:** Manasa (email to muhammad, copied to Lolly, 2026-12-07 16:40; muhammad answered at 17:00 promising the
  revised Spirit by 10 AM ET on 2026-12-08). muhammad gave the lookbook to Claude on 2026-12-08.
- **Attachment:** [mani-phase2-product-lookbook.txt](../attachments/2026-12-07-phase2-lookbook/mani-phase2-product-lookbook.txt),
  the text of the full lookbook (a Google Doc with tabs 01 Product Design Direction, 02 Library Color Palette, 03 App
  Screens, 04 Spirit; 114 pages as PDF on 2026-12-08, extracted with `pdftotext`). The PDF (45 MB, with every mockup)
  is too large for the repo: muhammad keeps it, and the email links to the live document ("Click Here to Access
  Lookbook"). Tab 04 holds no Spirit specification, only "We don't approve the current design. We need to see the
  spirit before implementing in onboarding": the Spirit's specification is her email above and her Slack note of
  2026-12-08 (a smooth dark centre that breathes, a soft layered halo, no dots or texture).
- **What it answers:** nothing; it sets Phase 2's visual direction and the onboarding sequence. The Spirit feedback
  repeats her earlier notes (the ones she says are "previous feedback").
- **Requirements drawn from it:** R274 to R284 in [requirements.md](../requirements.md); the Library document of 2026-12-08 is R285.
- **Left out for privacy:** email addresses; nothing else.

## Manasa's email

~~~~text
Hi Muhammad,

We've completed the onboarding designs for Phase 2 and are ready to share them with you.

Before beginning implementation, we need to finalize the MANI Spirit, as it is a key visual element within onboarding. Please prioritize the revisions based on our previous feedback so we can finalize the Spirit as soon as possible:

The inner circle needs to visibly expand and contract. The movement in the current version is too subtle and appears almost static.

The animation should create a continuous sense of movement, with the inner circle becoming smaller and larger in a gentle, rhythmic motion.

As the inner circle expands, the surrounding faded area should become more diffused, creating a softer transition between the center and the outer edges.

The movement should feel comforting and present without being intrusive or resembling a loading animation.

Please ensure the correct MANI green color code is being used.

We would like to prioritize these revisions and review the updated Spirit as soon as possible.

We have also completed the Phase 2 onboarding designs.

Phase 2 LookBook: Click Here to Access Lookbook

You can find the complete sequence, corresponding mockups, and implementation instructions in Tab 03: App Screens, under Part One: Onboarding Screens.

The following 15 screens are ready for implementation:

Take a Deep Breath
Breathing Complete (100%)
Meet mani
Verify Your Age
We Care (Under 18 Only)
Terms & Privacy
What Should We Call You?
How Are You Feeling Now?
What Would You Like to Focus On?
Your Personal Focus
How mani Helps
How Would You Like mani to Speak to You? (Directive, Reflective, Supportive)
MANI Helps You Stay Focused (Enable Notifications)
Membership / Access
Create an Account (Final Onboarding Screen)

The remaining Phase 2 onboarding screens, as well as Home, Chat, Library, and Get Help, screens will be shared with you tomorrow morning.

Please revise the MANI Spirit before proceeding with onboarding implementation. As you review the designs for the first 15 screens, please let us know if anything requires further clarification.

Thank you for your continued work, Muhammad. We're looking forward to seeing the next phase of MANI come together.

Best,
Manasa
~~~~

## What the lookbook sets, in short

The full text is in the attachment; these are the rules the screens are built to.

- **Brand:** primary green `#0e2e1e` everywhere outside a Library topic; variation comes from tonal gradients, not
  other colours. "mani" is lowercase in every heading and all copy. The headline is ivory; body copy is a light
  green shade, never white under a white heading.
- **Type:** Roca Two for the logo only; Libre Baskerville for headings (20 pt, subheadings 18 pt); Avenir for
  everything else (12 pt). Avenir ships with iOS only; Android falls back to its system sans (our choice,
  2026-12-08, to tell Manasa).
- **Spirit:** "organic, continuous, and calming"; the dedicated Spirit section the lookbook promises is not in it,
  so the email above is the Spirit's specification. The breathing screen's colours: background and inner circle
  `#0e2e1e`, outer circle `#47664E`. "Spirit is wrong — we must have a spirit of mani approved before we begin
  designing screens" (screen 03).
- **Progress bar:** on every onboarding screen from Verify Your Age to the final screen, directly beneath the status
  bar, filling left to right; going back returns it to that screen's level; We Care and Terms & Privacy stay at the
  age screen's level; not on the splash, not carried into Home.
- **Breathing (screens 01 and 02):** the ring fills for one minute, shows 100 %, and the app moves on by itself
  3 seconds later ("can mani take u through the next screen automatically and slowly once the breathing circle is
  complete? … we want it on a timer").
- **Capsules:** the same outline as the splash's Continue on every screen, extremely thin; the line glows subtly;
  a pressed capsule turns `#1B3d2B`; a chosen topic turns ivory. "Create an account" needs smaller icons.
- **Screens with mockups only** (no written copy): How are you feeling now (eight circles: Calm, Hopeful, Stressed,
  Worried, Overwhelmed, Frustrated, Drained, Unsure), Your Personal Focus (two views: "What would you like to
  achieve?" six tiles, and "What Is Within Your Control?" six tiles), How would you like mani to speak to you
  (Directive "Clear. Concise. Practical.", Reflective "Thoughtful. Perspective-building.", Supportive
  "Understanding. Encouraging.", "You can change this at any time."), Membership / Access (Choose Your Access:
  Individual Membership or Employer-Sponsored Access; plans Monthly $12.99, Annual $139.99 "BEST VALUE · SAVE 10%",
  7-Day Free Trial $0; Activate Your Access with an organization code; 14b is marked "REDO COPY").
- **Parts Two to Six** (first-time chat, Welcome back, Home, Chat, Library, the safety screens) are listed but
  "will be shared tomorrow morning"; Part Six is marked "still not created".
