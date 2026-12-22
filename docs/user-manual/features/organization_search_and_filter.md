# Searching and Filtering Organizations

Commutiny is organized around Canadian post-secondary institutions. Anyone can browse supported universities and colleges to check whether their school is participating, see which email domains are eligible for sign-up, and explore campus locations.

This guide explains how to find an institution using keyword search and Canadian province filtering.

---

## Prerequisites and Demo Access

Browsing and searching supported organizations is public and does not require an active login session.

If you want to test signing up or logging in after finding your organization:
- **Default demo credentials**: see the [Getting Started guide](../getting-started.md) or run `python manage.py seed`.
- **Public URL**: `/organizations/` (accessible via the **Organizations** link in the main navigation).

---

## Step-by-Step Instructions

### Step 1: Open the Organizations directory
1. Navigate to the Commutiny home page at `http://127.0.0.1:8000/`.
2. Click **Organizations** in the top navigation bar, or go directly to `http://127.0.0.1:8000/organizations/`.
3. You will see the **Supported organizations** page with a search form and a grid of active institutions.

### Step 2: Search by name or code
1. Locate the **Search** input field at the top of the page.
2. Enter part of an institution's name (for example, `Toronto` or `Waterloo`) or short code (for example, `uoft` or `ubc`). Search is case-insensitive.
3. Click the **Filter** button or press **Enter**.
4. The directory refreshes to show only matching institutions. The search box keeps your query so you know what is currently applied.

### Step 3: Filter by province
1. Locate the **Province** dropdown menu next to the search box.
2. Select a province (such as **British Columbia**, **Ontario**, or **Quebec**).
3. Click **Filter**.
4. Only institutions located in the selected province will be displayed.

### Step 4: Combine search and province filter
You can narrow down results using both criteria simultaneously:
1. Type a keyword into the **Search** field (e.g. `University`).
2. Select a province from the dropdown (e.g. `British Columbia`).
3. Click **Filter**.
4. Only institutions matching both the keyword and province will appear (e.g. University of British Columbia, University of Victoria).

### Step 5: Clear your search and filters
1. When a search query or province filter is active, a **Clear** button appears next to **Filter**.
2. Click **Clear** (or reset the form and click **Filter**) to return to the full list of all active organizations.

### Step 6: Handling empty results
If no institution matches your keyword or province:
- The page displays a message: **"No organizations match your search."**
- Click **Clear** or adjust your search keywords to view available institutions again.

---

## What to Check Next

- Click any institution name to view its **Organization Details** page (`/organizations/<code>/`).
- Verify the accepted **Email domains** (e.g., `@mail.utoronto.ca`) to ensure your student or staff email is supported.
- Review campus addresses to confirm carpool matching near your study or work location.
