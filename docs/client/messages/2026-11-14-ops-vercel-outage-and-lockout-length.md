# The Saturday error, the Vercel outage, and how long the test lockout should be

- **From:** Lolly, manasa and muhammad, 2026-11-16. From the mbox export `export_lolly_manasa.mbox` (exported 2026-11-24), filed 2026-11-28; email addresses left out.
- **Requirements drawn from it:** Operations, not chat: the lockout length is `CRISIS_PAUSE_SECONDS` (PORT-STATUS).

## Text

### Lolly Daskal, Mon, 16 Nov 2026 06:33:06 -0500: Error message on Saturday

> Muhammad, 
>
> On Saturday, I wanted to spend some time testing MANI and seeing the latest updates in practice, but unfortunately, I kept receiving this error message. I tried refreshing the page, signing out, and signing back in, but the same error continued to appear.
>
> I know how much work you're putting into improving the experience, and I really appreciate your efforts. I hope we can get this resolved quickly and make our app more reliable. 
>
> Lolly
>
> ￼

### Muhammad Umer, Mon, 16 Nov 2026 16:59:46 +0500: Re: Error message on Saturday

> Hi Lolly,
>
> I am sorry to hear you ran into errors while testing on Saturday. Thank you
> for sharing the screenshot. I looked into it and it appears the invoices
> for our Vercel Pro account haven't been paid, which is why the deployment
> isn't available.
> We need to pay those invoices so we can move forward with testing.
> Just to double-check, these are the invoices for Vercel Pro, not the
> OpenRouter credits.
>
> Best,
> Muhammad

### manasa reddy, Mon, 16 Nov 2026 07:51:36 -0500: Re: Error message on Saturday

> Hi Lolly and Muhammad,
>
> I reviewed the Vercel billing dashboard this morning. The October invoice
> is marked as paid with a $0 balance due, and all previous invoices are paid
> as well.
>
> I received a payment failure notification on November 1, but understood the
> issue had been resolved via help with the Vercel Support team. I re-entered
> the card information just now to ensure everything is current/up to date.
>
> Muhammad, could you please confirm whether the deployment is accessible
> again? If Vercel is still restricting access, I will need to investigate
> further with their support team.
>
> Thank you both!
>
> Manasa

### Muhammad Umer, Mon, 16 Nov 2026 17:59:21 +0500: Re: Error message on Saturday

> Hey Manasa and Lolly,
> Thank you for doing that, Manasa. The URL is now working so you should be
> able to test it now.
>
> Best,
> Muhammad.

### Lolly Daskal, Mon, 16 Nov 2026 08:18:57 -0500: Question for Muhammad

> If I trigger a crisis of harm will I be locked out of the testing for 24 hours? Is that activated for testing or it will just simulate it?

### Muhammad Umer, Mon, 16 Nov 2026 18:30:50 +0500: Re: Question for Muhammad

> Hi Lolly,
>
> It is currently activated for testing, so you will be locked out for only
> 15 minutes instead of 24 hours.
>
> Best,
> Muhammad
