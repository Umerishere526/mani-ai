# Expo Go UI review, by screen

- **From:** Manasa, email to muhammad, 2026-12-15 (given to Claude the same day).
- **Requirements drawn from it:** R443 to R461 in [requirements.md](../requirements.md).
- **What it overrides:** Visualization's "keep the existing dotted sphere and playback motion" from her
  [library motion message](2026-12-12-manasa-library-motion-and-expo-feedback.md) (R420): it now follows the image
  she shared.
- **Our recommendations on her open questions (muhammad, 2026-12-15), pending her approval:** Chat resumes the open
  conversation until the app is relaunched; Daily Practice rotates by date; the playback bar can be dragged before
  and during playback; Get Help takes solid mani green; Visualization is a flat disc of dots turning slowly; the
  menu's FAQ, Privacy, Terms and Feedback screens are built now and filled once she sends the copy. Built on a
  branch; nothing is published until she approves (muhammad, 2026-12-15).
- **Reply:** not yet sent.
- **Left out for privacy:** nothing.

## Her email, verbatim

Hi Muhammad,

I reviewed the latest build in Expo Go. I’ve grouped my feedback by screen below and included a few questions where I’d like your input before we make changes.

Returning-user screen and Home

Returning-user coming to home. The home screen looked blank for about four seconds where the name should have been, and the name only appeared after I tapped the screen. Please make sure the greeting and the user’s name appear as soon as the screen opens, without requiring a tap.
Daily Practice. Does the featured exercise currently change each day? If it stays fixed, can we enable a daily rotation so investors see a different practice when they come back on another day?
Chat

AI companion disclosure. Please move “MANI is an AI companion, not a therapist” slightly lower. It only needs a small adjustment.
Keyboard and hamburger menu. When I open the hamburger menu while typing in Chat, the keyboard stays open and covers the menu. Please dismiss the keyboard when the menu opens.
Returning to an active chat. If I accidentally tap Home and then go straight back to Chat, I’m asked to choose a style and start a new conversation. My preference is to resume the active conversation in that situation. What’s standard here? Is there a point when Chat should open a new session, and is the hamburger menu currently the only way to get back to the previous conversation?
Library exercise screens

Before playback. Please increase the description text size and add more space between the title and description. The two feel crowded at the top of the screen.
Playback slider. I can’t drag the slider to choose a starting point before pressing Play. Is that intentional, and do you recommend keeping it that way?
Header. Please remove the top bar between the back arrow and the Get Help Now button on the Library exercise screens.
During playback. Please lower the exercise title slightly to make better use of the open space below it.
Library exercise animations

Stories. Once the spiral is fully drawn, have a second shade fill the dots one by one in sequence. Each dot should stay filled with the new shade as the animation moves to the next, so the whole spiral gradually changes color. Please use another shade from the topic or exercise’s monochromatic palette and exclude the background color.
Meditation. I’m not seeing the color pass through the grid in the current build. Please use the HTML I shared as the reference for how the color moves across the stationary grid.
Visualization. The current animation reads like a globe. Please revisit the image I shared and match the form and movement we discussed.
Movement. The motion looks good. Please keep that motion and show only the dots.
Hamburger menu and Feedback

Privacy, Terms and Conditions, and FAQ. Can we add entries for all three in the menu? I have FAQ copy from the website that I can send over.
Feedback and contact. Can we make Feedback open a dedicated screen? Could we include a Contact MANI option there and consolidate the separate Get in Touch with MANI menu item?
Get Help

Background. I’m leaning toward using solid MANI green in place of the gradient to give this screen a more serious tone. What do you think?
Spacing. Please move the text under the Get Help heading and the options slightly lower, and add a little more space between the Call and Text capsules.
Thanks, Muhammad. Please let me know what you recommend on the open questions and when I can review the next build in Expo Go.

Also please cross reference my last feedback to ensure everything is addressed in the next build.

## Her clarification, the same day, verbatim

Muhammad a quick clarification in my email: for the movement exercises please remove the dots in the lines. I just want the lines and the current animation that exists. There are dots inside the lines that I want removed.

## Her approval and direction, 12:41 PM the same day, verbatim

Attachment: [her Visualization card](../attachments/2026-12-15-manasa-visualization-card.png).

Hi Muhammad,

Thank you for walking through each of these. Please proceed with the next Expo Go build for review with the following direction.

Chat
When someone taps Chat, please take them back to the conversation they were in, including when they reopen the app. If they haven’t started a conversation yet, open a fresh chat. They should also be able to start a new conversation using the new-chat icon, Start New Chat in the menu, or a topic on Home. Please keep Previous Chats available in the menu.

Playback slider
Please make the slider draggable both before pressing Play and during playback. If someone paused an exercise or is returning to it later, they should be able to pick up where they left off or go back to a section they want to hear again.

Visualization
Please use the attached Visualization card as the reference for the formation. Keep the flat, circular arrangement with the same irregular spacing, and use round dots throughout. The dots should have a mix of lighter and darker shades from the topic’s monochromatic palette, as shown in the reference. Let the whole formation rotate very slowly while a subtle pass of a slightly lighter shade travels across the dots, similar to the color pass on Meditation.

Movement
Please keep the four lines and their current animation. Remove the dots inside the lines so only the moving lines remain.

Daily Practice
I’ll select seven exercises from the existing Library across different topics and exercise types. Do you need them in rotation order, or would you like me to assign a specific exercise to each day of the week?

Menu and Feedback
I’ve attached the FAQ copy and will share the Privacy and Terms information shortly. For Contact MANI, could you confirm what happens when someone taps it? Will it open a pre-addressed email in their email app, or will they submit their message from the Feedback screen? I’ll confirm which inbox to use.

Thank you,
Manasa

FAQ COPY:

Muhammad please review this and let me know if there is anything you think we should add that I am missing based on your previous work on apps!

What can I use MANI™ for?
MANI™ offers emotional support for everyday life. You can talk through something that’s on your mind, reflect on a situation, or try a guided exercise. You can use it for things like stress, relationships, sleep, and workplace challenges, or simply when you want a moment to check in with yourself.

Where should I start?
If there’s something you’d like to talk through, tap Chat. If you’d prefer a guided exercise, try Daily Practice on Home or explore a topic in the Library.

How do I choose an exercise in the Library?
Start with a topic that feels relevant to you. Each exercise shows its type and duration so you can choose what fits the time you have and what you feel like doing.

Who can use MANI™?
The MANI™ app is designed for adults ages 18 and older.

Can I use MANI™ alongside therapy or coaching?
Yes. You can use MANI™ for everyday reflection and guided practice alongside the support you already receive. MANI™ is not a substitute for therapy, counseling, medical care, or crisis support.

Where can I find urgent support?
Tap Get Help in the app to find crisis support resources and see the available call and text options.

Who creates the Library exercises?
MANI™ develops its guided exercises with contributions from experienced professionals and subject matter experts. The exercises are informed by research, professional expertise, and practical experience.

Why is it called MANI™?
The name was inspired by the Sanskrit word manas, meaning “mind.” It reflects our commitment to helping people better understand themselves, navigate life’s challenges, and create meaningful change.
