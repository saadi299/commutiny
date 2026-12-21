# Reset your password

Follow these steps to recover access if you forgot your CarpoolCampus account password.

## Step-by-step instructions

1. Click **Log in** in the top navigation bar.
2. Below the password input, click **Forgot your password?** (or navigate directly to `/accounts/password-reset/`).
3. Enter your institutional email address (for example, `demo.student1@ontariotechu.net`) and click **Send reset link**.
4. You will see a confirmation screen telling you to check your inbox.
5. Open the password reset email:
   - In development or local testing, check the console output in the terminal where `python manage.py runserver` is running.
   - Look for the reset URL that begins with `http://localhost:8000/accounts/password-reset/...`.
6. Click the reset link or copy and paste it into your browser.
7. Enter your new password twice on the **Choose a new password** form and click **Save new password**.
8. After your password is updated, click **Log in** and sign in using your email address and new password.

## Good to know

- **Single-use link**: Reset links are cryptographically signed and can only be used once. Once submitted, the link is invalidated immediately.
- **Expiration**: Reset links expire after 3 days. If your link expires, simply submit a new reset request.
- **Privacy and security**: To prevent account enumeration, the reset request page shows the exact same confirmation message whether or not an account exists for that email address. No email is sent if the address is not registered.
- **Unrequested resets**: If you receive a reset email you did not ask for, you can safely ignore it. Your account password remains unchanged unless someone visits the link and sets a new password.

For demo accounts and initial login credentials, see [Getting started](../getting-started.md).
