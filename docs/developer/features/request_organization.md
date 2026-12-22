# Request New Organization

Allows prospective students, faculty, or staff to request adding their post-secondary institution or organization to Commutiny.

## Overview

Commutiny is structured around participating institutions. When a prospective user visits the platform and finds that their university or college is not yet supported, they can submit a public request specifying their institution's name, email domain, contact details, and optional notes.

Submissions enter the `OrganizationRequest` table with status `new`. Platform administrators can review requests in the Django admin interface and update their status to `approved` or `rejected`.

## Models

### `OrganizationRequest`

Defined in `organizations/models.py`:

| Field | Type | Description |
|---|---|---|
| `organization_name` | `CharField(200)` | Name of the requested organization or institution. |
| `email_domain` | `CharField(253)` | Primary email domain (e.g. `uoguelph.ca`), validated with `validate_domain`. |
| `contact_email` | `EmailField` | Contact email of the requester. |
| `message` | `TextField(blank=True)` | Optional additional context or notes. |
| `status` | `CharField(20)` | Review status: `new`, `approved`, or `rejected`. Default: `new`. |
| `created_at` | `DateTimeField` | Submission timestamp (`auto_now_add=True`). |

### Domain Validation

The `email_domain` field uses the shared `validate_domain` validator from `organizations.models`. In addition, domain inputs are normalized to lowercase on clean/save.

## Forms

### `OrganizationRequestForm`

Defined in `organizations/forms.py`:
- Model form backed by `OrganizationRequest`.
- Exposed fields: `organization_name`, `email_domain`, `contact_email`, and `message`.
- Cleans and lowercases `email_domain` using `validate_domain`.
- Styled with Tailwind utility classes matching the application theme.

## Views and URLs

- **URL**: `/organizations/request/` (namespace: `organizations:request`)
- **View**: `organizations.views.organization_request`
  - Publicly accessible GET/POST view.
  - On GET: renders empty `OrganizationRequestForm` at `organizations/organization_request.html`.
  - On valid POST: creates a new `OrganizationRequest` record with `status="new"`, sets a Django success flash message, and redirects to `organizations:list`.
  - On invalid POST: re-renders form with validation errors.

## Admin Interface

Registered in `organizations/admin.py` with `OrganizationRequestAdmin`:
- `list_display`: `organization_name`, `email_domain`, `contact_email`, `status`, `created_at`
- `list_filter`: `status`, `created_at`
- `search_fields`: `organization_name`, `email_domain`, `contact_email`
- `readonly_fields`: `created_at`

## Testing

Tests are located in `organizations/tests/test_organization_request.py`:
- Form renders with CSRF token for anonymous visitors.
- Valid submission creates an `OrganizationRequest` in the database with status `new`, displays a success message, and redirects to `organizations:list`.
- Invalid email address or invalid domain is rejected with form errors.
- Admin changelist lists requests and filters correctly by `status`.
