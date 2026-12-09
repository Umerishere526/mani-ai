# Manasa's screen-by-screen review of onboarding in Expo Go

- **From:** Manasa, email of 2026-12-09 1:34 AM to muhammad and Lolly, after going through the onboarding in Expo Go.
  muhammad replied at 5:28 AM that he would align every screen with the lookbook. muhammad gave Claude the thread the
  same day.
- **What it answers:** what is wrong across onboarding (logo, ™, the top bar, composition, capsule outlines, where the
  primary action sits) and on each of eighteen screens; that sign-up and sign-in fail for her.
- **Requirements drawn from it:** R310 to R330 in [requirements.md](../requirements.md).
- **What it overrides:** R297 (the question and "Begin" after the ring) and R298 (a breathing glow on outlines), both
  from our notes of the [design direction call](2026-12-08-design-direction-call.md).
- **Left out for privacy:** nothing.

## Across every onboarding screen

1. The mani logo is not in Roca 2.
2. The ™ is far too big and sits in the middle of the line; it belongs small, at the top right after "mani".
3. The logo, progress bar and back arrow do not sit where the mockups put them: on several screens the logo is under
   the progress bar, where every mockup has it on top.
4. Nearly every screen is top-heavy, with a large empty space below. The mockups show how the elements fill the phone
   screen and where empty space is left.
5. Capsule outlines are thin, light green and without any glow, as discussed on the call.
6. Continue and other primary actions sit where the mockups put them, not at the very bottom whatever is above them.

"These are not individual design preferences that need to be reconsidered on each screen. They are established design
requirements that should be applied consistently."

## Screen by screen

1. **Take a Deep Breath:** the ring pulses instead of the gentle breathing motion discussed. Logo typeface and ™ wrong.
   Keep the loading bar's progress and the colours.
2. **After Take a Deep Breath:** "How are you feeling" and "Begin" in the centre were never approved. The screen moved
   on to Meet MANI in under a second or two, too fast to answer or review. Follow the approved sequence for both the
   content and the transition.
3. **Meet MANI:** logo not in Roca 2, ™ too large and misplaced; the extra mani logo at the top left is not in the
   mockup; the spirit moves far too quickly (slow, consistent, controlled); the screen is bottom-heavy. Implement the
   mockup's layout.
4. **Verify Your Age:** capsule outlines glow; top-heavy, the bottom third empty; logo under the progress bar; logo
   type and ™ wrong.
5. **Terms & Privacy:** logo under the progress bar, type and ™ wrong; headings and copy too high; "I Accept" and its
   terms copy too far down, leaving a large gap; the capsule glows.
6. **What Should We Call You?:** the gradient's placement works. The seafoam green looks clinical: use the tonal green
   family provided. Logo under the progress bar. "What should we call you?" on one line. Continue does not change
   colour when selected.
7. **How Are You Feeling Now?:** the spacing between circles works. Circles very slightly smaller, for more room
   between the heading and the circles and between the last row and Continue. Logo, ™, navigation wrong.
8. **What Would You Like to Focus On?:** circles and spacing work. Thinner circle outlines. Move the grid down so the
   space from "Choose as many as you like" to the grid equals the space from the grid to Continue.
9. **Your Personal Focus (after Focus):** ombré correct; top-heavy, the bottom third empty; follow the composition
   image she provided. Keep the colours.
10. **Handle Challenges Effectively (follow-up):** the capsules' ombré works; top-heavy. "We do not need to introduce
    excessive spacing simply to fill the screen, but we also cannot leave one-third to two-thirds of our screens
    empty." Typing moves Continue up and the screen glitches; there is no way to finish typing and dismiss the
    keyboard.
11. **What Is Within Your Control?:** top-heavy; follow the mockup.
12. **How MANI Helps:** "MANI" in the content not in Roca 2; type larger; content spread over the screen (half of it is
    empty green, Continue at the very bottom); content and action should feel connected.
13. **How Would You Like MANI to Speak to You?:** ombré correct; extremely top-heavy.
14. **MANI Helps You Stay Focused:** a ™ in the heading while the logo's ™ is still misplaced; content fills a very
    small part of the screen; type, placement and actions to revisit. "One of the clearest examples of the
    discrepancy."
15. **Choose Your Access:** top-heavy; follow the mockup's composition.
16. **Membership:** content concentrated at the top; follow the lookbook's proportions.
17. **Create an Account:** top-heavy; the sign-in icons are small, not centred vertically in their capsules and too far
    left; "By continuing" sits directly under the Log In capsule in the mockup, not at the bottom edge.
18. **Welcome Back:** the empty bottom half is there only to make room for the email fields. The initial and the
    expanded state each need their own composition.

## Account access

Signing up says an account with her email already exists; signing in with the same details says no such account
exists. She tried several addresses. She asks for a working test email and password to reach the remaining screens,
and cannot finish her review until then.

## How she wants the work checked

Before the next deployment is shared, review each screen in Expo Go beside its mockup in the lookbook, so reviews can
focus on refinement. Raise any technical limitation at once. She asks for a timeline for the revisions and for the
test credentials.
