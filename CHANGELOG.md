# Changelog

All notable changes to this project. Newest first.

## 2027-01

- 2027-01-01 · test(dashboard): test cross-organization toggle in dashboard

## 2026-12

- 2026-12-31 · test(accounts): cover stale verification links and signed-in signup
- 2026-12-30 · test(matching): cover map, geocoding and cross-organization cache edge cases
- 2026-12-29 · test(accounts): cover demo member seeding edge cases
- 2026-12-27 · test(core): cover the admin labels of matching, carpool, safety and timetable models
- 2026-12-26 · test(organizations): cover organization loader edge cases
- 2026-12-25 · fix(config): stop WhiteNoise warning about staticfiles in tests
- 2026-12-24 · fix(config): make HSTS preload opt-in and clear the deploy check warning
- 2026-12-23 · test(config): add tests for config settings code paths
- 2026-12-22 · feat(core): release version 1.0 with the version in the footer (ROADMAP 8.17)
- 2026-12-22 · feat(carpools): add quick tags and private comments to ride feedback (ROADMAP 9.4)
- 2026-12-22 · feat(matching): reward common interests and add an icebreaker (ROADMAP 9.3)
- 2026-12-22 · feat(accounts): add program, department and hobbies to profiles (ROADMAP 9.2)
- 2026-12-22 · feat(timetables): give demo members realistic cohort timetables
- 2026-12-22 · feat(matching): redesign the match page and organization dashboard
- 2026-12-22 · feat(core): redesign sign-in, profile, timetable and requests screens
- 2026-12-22 · feat(matching): add a live map to matches and carpools
- 2026-12-22 · feat(core): turn the home page into a ride-app style landing page
- 2026-12-22 · feat(core): add Ontario Tech blue design system and app layout
- 2026-12-22 · feat(core): add a Render blueprint for free hosting and an admin account on deploy
- 2026-12-22 · fix(organizations): load Ontario organizations with the right province code
- 2026-12-22 · feat(core): rename the app to Commutiny everywhere (ROADMAP 9.1)
- 2026-12-22 · feat(matching): match across nearby organizations by opt-in (ROADMAP 8.15)
- 2026-12-22 · feat(core): improve accessibility and fix the crowded header (ROADMAP 8.14)
- 2026-12-22 · feat(api): add API documentation page (ROADMAP 8.13)
- 2026-12-22 · feat(api): add matches API (ROADMAP 8.12)
- 2026-12-22 · feat(api): add timetable API (ROADMAP 8.11)
- 2026-12-22 · feat(api): add REST API basics with access keys (ROADMAP 8.10)
- 2026-12-22 · feat(safety): block a member (ROADMAP 8.9)
- 2026-12-22 · feat(safety): report a member (ROADMAP 8.8)
- 2026-12-22 · feat(matching): show ratings on matches (ROADMAP 8.7)
- 2026-12-22 · feat(carpools): rate a carpool partner (ROADMAP 8.6)
- 2026-12-22 · feat(dashboard): chart members per campus (ROADMAP 8.5)
- 2026-12-22 · feat(dashboard): add member list for organization admins (ROADMAP 8.4)
- 2026-12-22 · feat(dashboard): manage campuses as organization admin (ROADMAP 8.3)
- 2026-12-22 · feat(dashboard): add organization dashboard (ROADMAP 8.2)
- 2026-12-22 · feat(accounts): add organization admin role (ROADMAP 8.1)
- 2026-12-22 · feat(matching): show what changed in my matches (ROADMAP 7.8)
- 2026-12-22 · feat(matching): add nightly reshuffle command (ROADMAP 7.7)
- 2026-12-22 · feat(carpools): warn when a carpool no longer fits (ROADMAP 7.5)
- 2026-12-22 · feat(matching): recalculate matches after a change (ROADMAP 7.4)
- 2026-12-22 · feat(timetables): detect commute changes (ROADMAP 7.3)
- 2026-12-22 · feat(timetables): import a timetable from CSV (ROADMAP 4.10)
- 2026-12-22 · feat(accounts): require typing DELETE to confirm account deletion (ROADMAP 3.10)
- 2026-12-22 · feat(carpools): seed demo carpools (ROADMAP 6.10)
- 2026-12-22 · feat(carpools): share contact details inside a carpool (ROADMAP 6.9)
- 2026-12-22 · feat(carpools): leave, remove a rider or end a carpool (ROADMAP 6.8)
- 2026-12-22 · feat(carpools): limit riders to the seats in the car (ROADMAP 6.7)
- 2026-12-22 · feat(matching): add matching preferences (ROADMAP 5.12)
- 2026-12-22 · perf(matching): calculate matches in a fixed number of queries (ROADMAP 5.11)
- 2026-12-22 · perf(matching): remember match results until something changes (ROADMAP 5.10)
- 2026-12-22 · feat(matching): add match detail page (ROADMAP 5.9)
- 2026-12-22 · feat(matching): filter matches by day, distance and role (ROADMAP 5.8)
- 2026-12-21 · feat(timetables): copy a day's classes onto other days (ROADMAP 4.9)
- 2026-12-20 · feat(timetables): show classes on a weekly grid (ROADMAP 4.5)
- 2026-12-20 · feat(core): make the app deployable with Postgres, WhiteNoise, gunicorn and SMTP (ROADMAP 8.16)
- 2026-12-19 · feat(accounts): let members delete their account (ROADMAP 3.10)
- 2026-12-18 · feat(accounts): add password reset by email (ROADMAP 3.7)
- 2026-12-18 · docs: rename project to Commutiny in README and add Phase 9 AI and networking to the roadmap
- 2026-12-17 · test(organizations): add tests for organization email lookup
- 2026-12-17 · feat(organizations): allow users to request a new organization (ROADMAP 2.8)
- 2026-12-16 · feat(organizations): add search and province filter to organization list (ROADMAP 2.7)
- 2026-12-14 · feat(organizations): add organization detail page (ROADMAP 2.6)
- 2026-12-14 · feat(carpools): add my carpools page (ROADMAP 6.6)
- 2026-12-14 · feat(carpools): create carpool groups on accept (ROADMAP 6.5)
- 2026-12-14 · feat(carpools): accept, decline or cancel requests (ROADMAP 6.4)
- 2026-12-14 · feat(carpools): add requests inbox (ROADMAP 6.3)
- 2026-12-14 · feat(carpools): send a carpool request from matches (ROADMAP 6.2)
- 2026-12-14 · feat(carpools): add carpool request model (ROADMAP 6.1)
- 2026-12-14 · feat(matching): add my matches page (ROADMAP 5.7)
- 2026-12-14 · feat(matching): score and rank matches (ROADMAP 5.6)
- 2026-12-14 · feat(matching): select match candidates (ROADMAP 5.5)
- 2026-12-14 · feat(matching): find shared commute days (ROADMAP 5.4)
- 2026-12-14 · feat(matching): seed demo home locations (ROADMAP 5.3)
- 2026-12-14 · feat(matching): add distance between members (ROADMAP 5.2)
- 2026-12-14 · feat(matching): add home location from postal code (ROADMAP 5.1)
- 2026-12-14 · feat(timetables): add daily commute times (ROADMAP 4.8)
- 2026-12-14 · feat(timetables): seed realistic demo timetables (ROADMAP 4.7)
- 2026-12-14 · feat(timetables): prevent overlapping classes (ROADMAP 4.6)
- 2026-12-14 · feat(timetables): edit and delete classes (ROADMAP 4.4)
- 2026-12-14 · feat(timetables): add a class to the timetable (ROADMAP 4.3)
- 2026-12-14 · feat(timetables): add my timetable page (ROADMAP 4.2)
- 2026-12-14 · feat(timetables): add class block model (ROADMAP 4.1)
- 2026-12-14 · refactor(accounts): add organization isolation helpers (ROADMAP 3.9)
- 2026-12-14 · feat(accounts): seed fictional demo members (ROADMAP 3.8)
- 2026-12-14 · feat(accounts): add edit profile page (ROADMAP 3.6)
- 2026-12-14 · feat(accounts): add member profile page (ROADMAP 3.5)
- 2026-12-14 · feat(accounts): add email verification (ROADMAP 3.4)
- 2026-12-14 · feat(accounts): add email login and logout (ROADMAP 3.3)
- 2026-12-14 · feat(accounts): add sign up with organization email (ROADMAP 3.2)
- 2026-12-14 · feat(accounts): add member profile model (ROADMAP 3.1)
- 2026-12-14 · feat(organizations): add supported organizations page (ROADMAP 2.5)
- 2026-12-06 · test(organizations): add model clean tests for campus postal codes
- 2026-12-04 · test(core): add unit test for health view function

## 2026-11

- 2026-11-28 · refactor(core): small code improvement
- 2026-11-26 · test(organizations): add campus clean validation and domain length tests
- 2026-11-21 · refactor(core): small code improvement
- 2026-11-19 · test(organizations): add tests for domain name validation function
- 2026-11-13 · feat(organizations): seed institutions from canadian universities yaml (ROADMAP 2.4)
- 2026-11-10 · feat(organizations): add campus model with postal code validation (ROADMAP 2.3)
- 2026-11-08 · test(organizations): add edge case tests for organization_for_email
- 2026-11-07 · feat(organizations): add email domain model and lookup service (ROADMAP 2.2)
- 2026-11-06 · test(core): assert about view uses core/about.html template
- 2026-11-05 · test(organizations): add test for organization province display name
- 2026-11-02 · feat(organizations): add organization model and admin interface (ROADMAP 2.1)

## 2026-10

- 2026-10-31 · feat(core): add responsive mobile navigation menu (ROADMAP 1.5)
- 2026-10-30 · feat(core): add site-wide context processor and footer details (ROADMAP 1.4)
- 2026-10-28 · feat(core): add friendly 404 and 500 error page templates (ROADMAP 1.3)
- 2026-10-28 · feat(core): add about page with privacy summary and nav link (ROADMAP 1.2)
- 2026-10-16 · feat(core): project setup, home page, seed command and documentation structure (ROADMAP 1.1)
