# Getting started

Welcome to Commutiny — a way to share the ride to campus with people from
your own university or organization.

## What you can do today

- Visit the home page and read how Commutiny works.
- Visit the About page to learn who Commutiny is for, how matching works, and how your privacy is protected.
- Sign up with your organization email.
- Add your timetable and see your matches.
- Ask a match to carpool, answer requests and see your carpools.

More features arrive regularly. See [the roadmap](../ROADMAP.md) for what is
coming next, and the [user manual index](index.md) for every step-by-step guide.

## Trying it on your computer

1. Install Python 3.11 or newer.
2. In the project folder, run:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements-dev.txt
   python manage.py migrate
   python manage.py seed
   python manage.py runserver
   ```

3. Open http://127.0.0.1:8000 in your browser.

## Demo accounts

| Who | Username | Password | Where |
|---|---|---|---|
| Site admin | `admin` | `carpool-admin-demo` | http://127.0.0.1:8000/admin |
| Demo student (Ontario Tech) | `demo.student1@ontariotechu.net` | `carpool-demo` | http://127.0.0.1:8000/accounts/login/ |
| Demo student (UofT) | `demo.student1@mail.utoronto.ca` | `carpool-demo` | same |
| Any demo student | `demo.student<N>@<domain>` (N = 1–27) | `carpool-demo` | same |

Demo accounts only exist on your own computer after running `seed`. Demo people
are fictional.

## Guides

- [Home page](features/home.md)
- [Getting around the app](features/design_system.md)
- [About & Privacy Summary](features/about.md)
- [Site settings & footer](features/site_settings.md)
- [Error pages](features/error_pages.md)
- [Organization Management](features/organization_model.md)
- [Email Domain Lookup](features/email_domain_lookup.md)
- [Campus Management](features/campus_model.md)
- [Seeded Canadian Universities](features/seed_canadian_universities.md)
- [Supported organizations](features/supported_organizations.md)
- [Search and filter organizations](features/organization_search_and_filter.md)
- [Organization detail page](features/organization_detail.md)
- [Request a new organization](features/request_organization.md)
- [Sign up](features/signup.md)
- [Log in and log out](features/login_logout.md)
- [Reset your password](features/password_reset.md)
- [Confirm your email](features/email_verification.md)
- [Your profile](features/profile_page.md)
- [Edit your profile](features/profile_edit.md)
- [Your interests](features/interests.md)
- [Delete your account](features/delete_account.md)
- [Demo members](features/demo_members.md)
- [Your organization is private](features/organization_isolation.md)
- [Class blocks](features/class_blocks.md)
- [My timetable](features/timetable_page.md)
- [Add a class](features/add_class.md)
- [Edit or delete a class](features/edit_delete_class.md)
- [Copy a day's classes](features/copy_day.md)
- [Import your timetable](features/import_timetable.md)
- [Overlapping classes](features/class_overlap.md)
- [Demo timetables](features/demo_timetables.md)
- [Your commute](features/commute_times.md)
- [Your approximate home location](features/home_location.md)
- [How distance is measured](features/distance.md)
- [Demo home locations](features/demo_home_locations.md)
- [Shared commute days](features/shared_days.md)
- [Who can you be matched with?](features/match_candidates.md)
- [Match score](features/match_score.md)
- ["You both like…"](features/interest_matching.md)
- [Your matches](features/matches_page.md)
- [The map](features/live_map.md)
- [Filter your matches](features/match_filters.md)
- [See why someone is a match](features/match_detail.md)
- [Matching preferences](features/matching_preferences.md)
- [When do my matches update?](features/match_cache.md)
- [Carpool requests (admins)](features/carpool_request_model.md)
- [Ask a match to carpool](features/send_request.md)
- [Your carpool requests](features/requests_inbox.md)
- [Answer a carpool request](features/respond_requests.md)
- [Carpool groups](features/carpool_groups.md)
- [My carpools](features/my_carpools.md)
- [Set the seats in your car](features/carpool_seats.md)
- [Leave or end a carpool](features/leave_carpool.md)
- [Contact your carpool](features/contact_details.md)
- [When timetables change](features/what_changed.md)
- [Rate a carpool partner](features/ratings.md)
- [Feedback after a ride](features/ride_feedback.md)
- [Report or block someone](features/report_and_block.md)
- [Match with nearby organizations](features/cross_organization.md)
- [API for developers](features/api.md)
- [Member profiles](features/member_profile.md)
- [For organization admins](for-org-admins.md)
