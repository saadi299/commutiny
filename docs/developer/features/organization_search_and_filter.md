# Organization Search and Province Filter

## Overview

The supported organizations page (`/organizations/`) allows prospective and existing members to discover which universities and colleges have active carpool networks on Commutiny. As the list grows across Canadian institutions, users need to quickly find their institution by keyword or narrow down results by province/territory.

Task 2.7 adds a GET search and filter form that supports:
- Case-insensitive search (`q`) across organization name and short code.
- Province dropdown filter (`province`) populated with standard Canadian province choices.
- Combined text search and province filter.
- Form field state preservation across requests.
- Clear button to reset filters when any search or filter parameter is active.
- Informative empty state message when no organizations match the criteria.

## Files Involved

- `organizations/views.py`: `organization_list` view handles parameter extraction, filtering, and template context.
- `organizations/templates/organizations/organization_list.html`: Search and filter form, list display, and empty state.
- `organizations/tests/test_views.py`: Test coverage for query parameter filtering, combinations, empty states, and form value retention.
- `docs/developer/features/organization_search_and_filter.md`: This architecture specification.
- `docs/user-manual/features/organization_search_and_filter.md`: End-user instructions.

## Technical Architecture & Query Construction

### Query Parameters

The view accepts two optional GET parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `q` | `str` | Text search matching organization `name` or `code` (case-insensitive substring match). |
| `province` | `str` | Two-letter Canadian province/territory code (e.g., `ON`, `BC`, `QC`). |

### Query Construction in `organizations/views.py`

The base queryset is defined by `active_organizations()`:
```python
def active_organizations():
    """Active organizations with their domains and campus count, in two queries."""
    return (
        Organization.objects.filter(is_active=True)
        .annotate(campus_count=Count("campuses", distinct=True))
        .prefetch_related(
            Prefetch("email_domains", queryset=EmailDomain.objects.order_by("domain"))
        )
        .order_by("name")
    )
```

The `organization_list` view filters this queryset:
```python
query = request.GET.get("q", "").strip()
province = request.GET.get("province", "").strip()

organizations = active_organizations()

if query:
    organizations = organizations.filter(Q(name__icontains=query) | Q(code__icontains=query))

if province:
    organizations = organizations.filter(province=province)
```

### Context Variables

The view passes the following context variables to `organizations/organization_list.html`:

- `organizations`: The filtered `Organization` queryset.
- `query`: The sanitized query string from `request.GET.get("q", "").strip()`.
- `selected_province`: The selected province code from `request.GET.get("province", "").strip()`.
- `provinces`: `Province.choices` (iterable of `(code, label)` tuples) for rendering the select options.

### Empty State Handling

When no organizations match the query, the template renders:
- If a query or province filter was applied: `No organizations match your search.` (containing `"No organizations match"`).
- If no active organizations exist at all: `No organizations match`.

## Design Decisions

1. **Standard GET Form**:
   Using standard browser GET requests allows search results to be easily bookmarked, shared, and navigated using browser history without client-side JavaScript dependencies.

2. **Case-Insensitive Substring Match**:
   `Q(name__icontains=query) | Q(code__icontains=query)` ensures users can search by acronyms like `"uoft"` or parts of the formal name like `"toronto"`.

3. **Retaining Form State & Clear Action**:
   The `value="{{ query }}"` attribute on the text input and `selected` attribute on matching `<option>` tags ensure users can see their current filters. When either filter is active, a "Clear" link pointing to `{% url 'organizations:list' %}` allows one-click reset.

4. **Constant Query Count Preservation**:
   Filtering is performed on the pre-annotated and prefetched queryset before template evaluation, maintaining fixed query counts regardless of result count.

## Tests

Test coverage in `organizations/tests/test_views.py` validates:
- `test_list_search_by_name`: Searching for a substring in an organization's name returns matching items and excludes non-matching items.
- `test_list_search_by_code`: Searching by code (e.g., `"ubc"`) matches the expected institution.
- `test_list_filter_by_province`: Selecting a province code filters results to institutions located in that province.
- `test_list_search_and_province_filter_combined`: Combining `q` and `province` filters on both conditions simultaneously.
- `test_list_search_empty_results`: Verifies that `"No organizations match"` is displayed when no records match.
- `test_list_preserves_form_values_and_has_clear_button`: Checks that submitted query parameters appear in input values and that a "Clear" link is rendered.
