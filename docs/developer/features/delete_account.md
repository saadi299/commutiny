# Delete my account

Roadmap: 3.10

## What it does
- `/accounts/delete/` (`accounts:delete_account`, member profile required) shows
  what will be removed and asks for the current password.
- `accounts.forms.DeleteAccountForm` checks the password with
  `user.check_password`; a wrong or empty password shows an error and deletes
  nothing.
- On success the view logs the member out, deletes the Django user inside one
  transaction, shows "Your account and all your data were deleted." and redirects
  to the home page.
- The profile page links to the delete page ("Delete my account").

## What gets deleted
Deleting the user cascades through the existing `on_delete=CASCADE` relations:

| Data | Relation |
|---|---|
| Member profile | `MemberProfile.user` |
| Classes (and so commute times, which are computed from them) | `ClassBlock.profile` |
| Carpool requests sent or received | `CarpoolRequest.sender` / `receiver` |
| Carpools the member drives (riders lose that group) | `Carpool.driver` |
| Places in other members' carpools | `CarpoolMember.profile` |

The organization, its campuses and other members are untouched
(`MemberProfile.organization` is `PROTECT`, nothing points back from them).

## Design
- A GET only renders the confirmation page; deletion needs a POST with the
  password, so a link or prefetch cannot remove an account.
- Only `request.user` is ever deleted: the view takes no id, so one member
  cannot delete another, in or outside their organization.
- Staff accounts without a member profile get a 404 from `profile_required`;
  they are managed in the Django admin.

## Files
`accounts/forms.py`, `accounts/views.py`, `accounts/urls.py`,
`accounts/templates/accounts/delete_account.html`,
`accounts/templates/accounts/profile.html`.

## Tests
`accounts/tests/test_delete_account.py`: login required, link on the profile page,
confirmation text, GET does not delete, wrong or empty password keeps the account,
correct password deletes and logs out, linked classes, requests and carpools are
removed while other members' carpools stay, and only the own account is deleted.

## Demo data
None needed. With `python manage.py seed`, log in as a demo student and delete the
account; running `seed` again recreates it.
