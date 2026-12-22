# Accessibility

Roadmap: 8.14

- "Skip to main content" link, a named main menu, and `aria-current` on the
  current page.
- Help text and errors are linked to their field (ids ending in `_helptext` and
  `_error`, which Django points to).
- White text sits on `brand-500` (#0077ca) or darker, which passes WCAG AA contrast.
- Escape closes the mobile menu. The menu button now shows below 1024 px,
  because the full menu pushed **Log out** off the screen on smaller windows.

`core/tests/test_accessibility.py` checks every main page for one main heading,
unique ids and a label on every field. Add new pages to its lists.
