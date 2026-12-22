# Delete my account

Roadmap: 3.10

## What it does
- `/accounts/delete/` (`accounts:delete_account`, member profile required) shows
  what will be removed and asks the member to type `DELETE` to confirm.
- `accounts.forms.DeleteAccountForm` validates that the confirmation field
  strictly matches the string `"DELETE"`. An incorrect, blank, or lower-case
  entry displays an error and leaves the account untouched.
- On valid confirmation POST, the view logs the member out, deletes the Django
  user inside a database transaction, sets a success message ("Your account and
  all your data were deleted."), and redirects to the home page.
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
- A GET only renders the confirmation page; deletion requires a POST with
  `confirmation="DELETE"`, preventing accidental deletion via link prefetching or
  accidental clicks.
- Typing `"DELETE"` explicitly forces user intent without requiring password
  re-entry, consistent with common user confirmation patterns.
- Only `request.user` is deleted: the view accepts no user identifier from the
  request or URL parameters, preventing any member from deleting another member's
  account.
- Staff accounts without a member profile get a 404 from `profile_required`;
  they are managed in the Django admin.

## Files
`accounts/forms.py`, `accounts/views.py`, `accounts/urls.py`,
`accounts/templates/accounts/delete_account.html`,
`accounts/templates/accounts/profile.html`.

## Tests
`accounts/tests/test_delete_account.py`: login required, link on the profile page,
confirmation text rendered, GET does not delete, wrong or empty confirmation keeps the account,
typing `"DELETE"` deletes the account and logs out, linked classes, requests, and carpools are
removed while other members' carpools remain untouched, and only the authenticated user's own account is deleted.

## Demo data
None needed. With `python manage.py seed`, log in as a demo student and delete the
account; running `seed` again recreates it.
