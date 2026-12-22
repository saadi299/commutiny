# Viewing Organization Details

Learn how to view the campuses, street addresses, postal codes, and eligible email domains for an organization participating in Commutiny.

## Overview

Each participating university or college maintains a public profile that shows:
- The full institution name, province, and official website link.
- Accepted email domains for sign-up (for example, `@uwaterloo.ca`).
- All recognized campuses, including their street addresses and postal codes.

This helps students, faculty, and staff verify that their institution and campus are supported before signing up.

---

## Step-by-Step Instructions

1. **Open the organizations list**
   - In your browser, navigate to:
     ```text
     http://127.0.0.1:8000/organizations/
     ```
   - You can also click the **Organizations** link in the main navigation bar.

2. **Select an organization**
   - Locate the organization you want to inspect (e.g., *University of Waterloo* or *University of British Columbia*).
   - Click the organization name to open its detail page.

3. **Check supported email domains**
   - Under the **Eligible email domains** section, review the list of email suffixes.
   - Any institutional email ending in one of these domains can be used to register an account.

4. **Review campuses and locations**
   - Scroll down to the **Campuses** section.
   - View each campus name, full street address, and Canadian postal code.

5. **Navigate back**
   - Click **← Back to all organizations** at the top or bottom of the page to return to the full directory.

---

## Direct URL Access

You can navigate directly to any active organization using its unique short code:
```text
http://127.0.0.1:8000/organizations/<code>/
```

Examples:
- University of Waterloo: `http://127.0.0.1:8000/organizations/uwaterloo/`
- University of Toronto: `http://127.0.0.1:8000/organizations/utoronto/`

If an organization code does not exist or has been deactivated, the server will display a `404 Not Found` page.
