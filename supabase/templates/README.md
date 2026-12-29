# Account emails

Paste each file into Supabase under Authentication > Emails > Templates. Editing templates needs custom SMTP.

| Template in Supabase | File | Subject |
| --- | --- | --- |
| Confirm sign up | `confirm-signup.html` | Your TraceWard AI confirmation code |
| Reset password | `reset-password.html` | Your TraceWard AI password reset code |
| Magic link or OTP | `login-code.html` | Your TraceWard AI login code |

The text says that a code works for 1 hour. Change it if the "Email OTP expiration" setting changes.

The logo and banner are `web/public/email-logo.png` and `email-banner.jpg`, loaded from the Site URL. They show in emails only after the website with these files is live.
