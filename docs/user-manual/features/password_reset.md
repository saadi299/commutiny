# Reset your password

## Try it
1. Click **Log in** in the header, then click the **Forgot your password?** link under the login form.
2. Enter the institutional email address you signed up with (for example, `demo.driver1@ontariotechu.net`) and click **Send reset link**.
3. You will see a confirmation page explaining that if an account exists for that email, a reset link has been sent.
4. Open the email and click the password reset link. In local development, the reset email is printed directly to the terminal console running `python manage.py runserver`.
5. Enter a new password twice on the **Choose a new password** page and click **Save new password**.
6. You will see a confirmation screen that your password has been set. Click **Log in** and log in with your new password.

## Good to know
- **Security & Privacy:** For privacy reasons, the confirmation page displays the exact same message whether the email address is registered or unknown, preventing email enumeration.
- **Single-use Links:** The reset link can only be used once. If you need to change your password again or if the link expires, request a new reset link.
- **Unrequested Resets:** If you receive a password reset email that you did not request, you can safely ignore it. Your existing password will remain unchanged.

Try it with a demo account such as `demo.driver1@ontariotechu.net` (see [Getting started](../getting-started.md)).
