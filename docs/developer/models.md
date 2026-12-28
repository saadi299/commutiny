# Data models

The current list of models. Each feature that adds or changes a model updates
this page.

| App | Model | Purpose | Added |
|---|---|---|---|
| django.contrib.auth | User | login account | 1.1 |
| organizations | Organization | Educational institution or organization for member carpooling | 2.1 |
| organizations | EmailDomain | Email domain associated with an organization for member domain matching | 2.2 |
| organizations | Campus | Physical campus or location with coordinates and postal code validation | 2.3 |
| organizations | OrganizationRequest | Request by a user to add a new institution/organization to Commutiny | 2.8 |
| accounts | MemberProfile | Member's organization, campus, role, home postal code and interests (program, department, hobbies) | 3.1, 9.2 |
| timetables | ClassBlock | One weekly class: course, weekday, times, campus | 4.1 |
| matching | GeocodeCache | Approximate coordinates per postal code (looked up once) | 5.1 |
| matching | MatchingPreference | A member's distance, time and shared-day limits | 5.12 |
| matching | MatchCache | A member's calculated match scores | 5.10 |
| timetables | CommuteSnapshot | A member's commute times when last checked | 7.3 |
| timetables | CommuteChange | One weekday whose commute times changed | 7.3 |
| matching | MatchSnapshot | A member's match scores when last calculated | 7.4 |
| matching | MatchChange | How a match with one person last changed | 7.8 |
| carpools | CarpoolRequest | A member asking another to carpool, with status | 6.1 |
| carpools | Carpool | A driver's carpool to one campus | 6.5 |
| carpools | CarpoolMember | A rider in a carpool | 6.5 |
| carpools | Rating | One member's stars, quick tags and private comment for a carpool partner | 8.6, 9.4 |
| safety | Report | A report about a member for their organization's admins | 8.8 |
| safety | Block | Two members hidden from each other | 8.9 |

Planned models are described in [organizations.md](organizations.md) and in the
roadmap.

## Admin labels

Each model's `__str__` is the label Django admin shows for a row, so admins
can tell rows apart without opening them. Labels for member data name the
member as `username (organization code)`, for example
`ann@uoft.ca (uoft) blocked ben@uoft.ca (uoft)`. Reports show only the
reason and status, for example `Repeatedly did not show up (open)`.

`core/tests/test_model_labels.py` checks the labels of the matching,
carpools, safety and timetables models. Change the test together with a
label.
