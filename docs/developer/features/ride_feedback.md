# Post-ride feedback

Roadmap: 9.4

## What it does

The rating page (8.6) now also takes quick tags and a short comment:

- **What went well?**: On time, Friendly, Safe driving, Clean car, Great
  conversation.
- **Anything wrong? (private)**: Often late, Did not show up, Felt unsafe,
  Rude or disrespectful.
- **Short comment** (up to 300 characters, private).

Only people who rode together can leave feedback: the same `can_rate` rule
as stars (an accepted request between the two, also after leaving).

## Privacy

| What | Who sees it |
| --- | --- |
| Positive tags | Everyone who can see the member as a match, as counts ("On time ×2") on the match page, only once the member has at least `MIN_RATINGS_SHOWN` (3) ratings |
| Negative tags and comments | Organization admins only, under **Reports → Private ride feedback** |
| Who said what | Organization admins only |

The rated member never sees negative tags or comments.

## Files

| File | Role |
| --- | --- |
| `carpools/models.py` | `Rating.tags` (comma-separated keys) and `Rating.comment` |
| `carpools/feedback.py` | Tag lists, `positive_tag_counts`, `private_feedback`, `tag_labels` |
| `carpools/forms.py` | `RatingForm` with `good` and `bad` checkbox groups; `save()` stores both in `tags` |
| `carpools/templates/carpools/rate.html` | Star cards, tag pills and comment |
| `matching/templates/matching/match_detail.html` | "What carpool partners say" (`data-testid="praise"`) |
| `dashboard/templates/dashboard/reports.html` | Private ride feedback (`data-testid="private-feedback"`) |
| `carpools/demo.py` | Demo ratings carry positive tags |

## Tests

`carpools/tests/test_feedback.py`.
