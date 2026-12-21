# Privacy Policy and Terms & Conditions: her drafts, her questions, and what she asked us to change

- **From:** Manasa, three emails muhammad pasted to Claude on 2026-12-21. The dates each was received were not given.
- **Attachments:** [MANI_App_Privacy_Policy.docx](../docs/MANI_App_Privacy_Policy.docx) and
  [MANI_App_Terms_and_Conditions.docx](../docs/MANI_App_Terms_and_Conditions.docx), her drafts.
- **Requirements drawn from it:** R554 to R567 in [requirements.md](../requirements.md).
- **What it conflicts with:** the decision that MANI is US only (R564); see "Conflicts" in requirements.md.
- **Replies:** muhammad answered each email the same day. His replies are not kept here; what they committed to is
  in the notes of the requirements.

## Email 1, verbatim

> Good morning, Muhammad,
>
> Attached are the draft Privacy Policy and Terms & Conditions for the MANI app. Could you review both before implementing them? I’d like your thoughts on the wording, anything that doesn’t match how the app works today, and anything you think we should clarify for users.
>
> In particular, could you confirm:
>
> What chat information goes through OpenRouter to the model provider, and what logging, retention, and model training settings apply at each step?
> Who can access chat transcripts and safety records in the admin view, and what can each role see?
> When someone requests deletion of a chat or account, what gets deleted, what may remain in logs or backups, and which steps are handled manually?
> Once I’ve reviewed your feedback and confirmed the copy, I’d like both documents available from the Terms & Privacy screen after sign-up and from the app menu. Users should be able to open both before accepting the Terms. If you see a better way to place them in the current flow, I’d like your take on that too.
>
> Thanks,
> Manasa

## Email 2, verbatim (her reply to muhammad's answers to the three questions)

> Hi Muhammad,
>
> Thank you for going through both drafts and answering each question so clearly. This gives me what I need to make the Privacy Policy more specific about what goes to the AI providers, what authorized admins can see, and what users can delete themselves.
>
> I agree with keeping Settings → Delete Account as the self-service option for now. For individual chats, I’d like the policy to explain that someone can contact MANI to request deletion. There’s no need to add a delete button before the 22nd.
>
> Before I finalize the copy, could you confirm three details?
>
> AI providers. Does OpenRouter keep any message or reply text for our account, or just request details like size, cost, and time? What retention period applies to our OpenAI route, and can you confirm that the Azure fallback on our configuration retains no chat content? I’d like the policy to describe training and retention separately.
> Test review mode. Is the 14-day full-text logging disabled for the investor build? I want to confirm which rules apply to the conversations investors have in Expo Go.
> Deletion. When someone deletes their account, can any of their data remain in backups or logs, and for how long? For a manual single-chat deletion, does that also remove the associated summaries, safety alerts, and review notes?
> Please send your suggested wording and thoughts on where the documents should sit in the app when you have them. I’ll review those alongside your answers and send you the copy I’d like implemented.
>
> Thanks,
> Manasa

## Email 3, verbatim (her reply to muhammad's three details and sixteen suggested changes)

> Hi Muhammad,
>
> Thank you for taking the time to review both documents so thoroughly and explain the reasoning behind each suggested change. This is exactly the level of technical clarity I wanted before finalizing the language.
>
> I’ve addressed your points below.
>
> 1. AI Providers
>
> I’ll review the OpenRouter account settings and send you the requested screenshots.
>
> Our intended approach is to prevent conversation content from being used for model training and, wherever technically possible, prevent external providers from retaining conversation content.
>
> Once you’ve reviewed the screenshots, please confirm whether we can enforce zero data retention across the entire processing chain, including OpenRouter, our primary model provider and any fallback providers. I would also like to understand what happens if a provider that meets these requirements is temporarily unavailable.
>
> We can finalize this section once those settings have been verified.
>
> 2. Test Review Mode
>
> I understand the distinction between the conversation stored in the user’s account and the additional copy retained for testing and response-quality review.
>
> I would like to retain our ability to review conversations conducted through our internal testing accounts, but I would prefer not to automatically include investor accounts in this process.
>
> Is it possible to enable test review mode at the account level rather than across the entire build? This would allow us to continue evaluating MANI internally without automatically retaining additional copies of investor conversations for review.
>
> Additionally, when test review mode is disabled, under what circumstances can an administrator still access the original conversation?
>
> I want us to establish a clear distinction between internal testing, investor access and the privacy practices we adopt for public launch.
>
> 3. Account and Conversation Deletion
>
> Thank you for confirming the retention periods for backups and logs, as well as what is removed when an individual conversation is deleted.
>
> I agree that deleting a conversation should not allow someone to bypass an active safety restriction.
>
> However, rather than making the deletion of a conversation dependent on resolving a safety concern, can we separate the active restriction from the conversation itself? Ideally, someone should be able to request deletion of their conversation without that action automatically removing an active account-level safety restriction.
>
> Please let me know what this would require technically and whether there are any implications for our existing safety implementation.
>
> 4. Privacy Policy
>
> I’ve reviewed your nine suggested changes.
>
> Point 1: Agreed. Let’s include an effective date and version number in both documents and maintain a record of each user’s acceptance.
> Points 2–3: Agreed. The policy should accurately reflect what information is collected, what is associated with an account and what is stored locally on the device.
> Point 4: Agreed in principle. I would like to finalize the wording once we establish the distinction between internal testing and other user accounts.
> Point 5: Pending confirmation of the OpenRouter settings and provider retention requirements.
> Point 6: Agreed regarding authorized administrative access and access logging. The permitted purposes and circumstances for reviewing conversations will need to reflect our decision on test review mode.
> Point 7: Let’s explicitly distinguish ordinary conversation retention, the 14-day test review retention period, the seven-day backup retention period and the seven-day log retention period.
> Point 8: Agreed regarding self-service account deletion and contacting MANI for individual conversation deletion. The wording should also account for the limited backup retention period and any applicable exceptions.
> Point 9: Agreed.
> 5. Terms & Conditions
>
> Point 10: Agreed. Let’s use “Terms & Conditions” consistently throughout the app.
> Points 11–12: Our intended initial public launch is in the United States. However, I will also be demonstrating MANI to prospective investors in India. Can we distinguish US public availability from authorized international preview access? We should also ensure that emergency guidance is appropriate for the person’s location.
> Point 13: Agreed. The wording should accurately communicate that a safety-related pause can apply across conversations.
> Point 14: Agreed. Investor preview access will be free, and no charges should be incurred during this period. We will establish comprehensive membership, billing, renewal, cancellation and employer-sponsored access terms before introducing paid access.
> Point 15: Agreed.
> Point 16: Agreed. We will have the documents reviewed by legal counsel before public launch, including the applicable state privacy requirements and provisions you identified.
> I would also like to review your recommendations regarding where both documents should be accessible within the app, including how acceptance is recorded during onboarding and how users can access the current versions after creating an account.
>
> Once we resolve the remaining technical questions, I’ll consolidate the revisions into the final documents for implementation.
>
> Thank you again for being so thorough with this. I appreciate you taking the time to ensure that what we communicate to users accurately reflects how MANI operates.
>
> Best,
> Manasa

## How muhammad read it (2026-12-21)

- "The 22nd" in email 2 is not explained in the emails.
- Test review mode per account is built, and an admin keeps opening every conversation as now. Her question about a
  line between internal testing, investors and public launch for admin access is still hers to answer.
- A restriction is separated from its conversation, and the safety alert stays without the conversation (the choice
  muhammad recommended to her; she has not answered).
- The seven-day backup and log periods she quotes are from muhammad's reply.
