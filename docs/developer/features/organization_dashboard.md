# Organization admins and dashboard

Roadmap: 8.1 to 8.5

`MemberProfile.is_org_admin` is set by a site admin in Django admin.
`dashboard.permissions.org_admin_required` lets in only admins with a confirmed
email (others get a 404) and sets `request.organization`, which every query uses.

| Address | Shows |
|---|---|
| `/dashboard/` | counts, open reports, members per campus as bars |
| `/dashboard/members/` | first name, email, campus, role, confirmed, joined; search, 50 per page |
| `/dashboard/campuses/` | add, edit or delete campuses |
| `/dashboard/reports/` | reports to review |

- Postal codes and timetables are never shown to admins.
- A campus with members, classes or carpools cannot be deleted, because that
  would delete members' classes.
- Admins do not see reports about themselves; the site admin does.

Demo: `demo.student1` of every organization is an admin.
Tests: `dashboard/tests/test_dashboard.py`.
