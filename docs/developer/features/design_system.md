# Design system and app layout

The look of every page comes from one small design system, inspired by
Ontario Tech's navy and blue.

## Files

| File | Purpose |
| --- | --- |
| `static/css/app.css` | Fonts, colour variables and components (`.btn`, `.card`, `.badge`, `.avatar`, `.toast`, `.meter`, `.score-ring`, `.map`, `.empty-state`, `.page-header`). Plain CSS, so it works with or without a Tailwind build. |
| `static/js/tailwind.config.js` | Theme for the Tailwind Play CDN: `brand` (navy and blue), `accent` (orange), `font-display`, `shadow-card`, `shadow-lift`. |
| `static/fonts/` | Self-hosted Inter and Plus Jakarta Sans (SIL Open Font License). No third-party font requests. |
| `templates/partials/icon.html` | Outline icons by name: `{% include "partials/icon.html" with name="car" cls="h-5 w-5" %}`. |
| `templates/partials/logo.html` | The logo mark and site name. |

## Colours

| Token | Hex | Use |
| --- | --- | --- |
| `brand-800` | `#003c71` | Navy: headings, dark panels, logo |
| `brand-500` | `#0077ca` | Blue: primary buttons, links, active states |
| `brand-50` | `#eef6fd` | Soft blue backgrounds |
| `accent-500` | `#e75d2a` | Small highlights such as the request count |

## Layout

- A sticky, translucent header holds the logo, the main sections and an
  account menu (a `<details>` element, so it needs no JavaScript).
- Signed-in members get a bottom tab bar on phones (`.tabbar`, hidden from
  768px up): Matches, Carpools, Requests, Timetable, Profile. The current
  section is marked with `aria-current="page"`.
- Visitors keep the hamburger menu (`#mobile-menu`) for Organizations and About.
- Form inputs inside `<main>` are styled globally, so every form matches
  without per-field classes.
- Templates use `{% block hero %}` for full-width sections above `<main>`.

## Tests

`core/tests/test_layout.py` checks that the stylesheet and theme load, that
only members get the tab bar, and that the theme keeps the brand colours.

## Screens

| Screen | Pattern |
| --- | --- |
| Log in, Sign up | Split card: navy panel (`accounts/_auth_panel.html`) beside the form |
| My profile | Cover banner, large avatar, detail tiles and a settings list |
| My timetable | Navy commute summary, blue class blocks on the week grid, day cards |
| Requests | Segmented Received/Sent control and request cards (`carpools/_request_card.html`) |
| Match detail | Navy profile header with a white score ring, score meters, shared-day table and a Ride together card |
| Org dashboard | Segmented section switch (`dashboard/base.html`), large stat cards, gradient bars |
| Forms | `accounts/_field.html` uses `.field-label`, `.field-help` and `.field-error` |

Common old utility strings were mapped to design-system classes (`.card`,
`.btn`, `.badge`, `.empty-state`), so smaller pages share the same look.
