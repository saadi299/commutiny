# Ratings

Roadmap: 8.6, 8.7

`/carpools/rate/<member>/` saves one `Rating` (1 to 5 stars) per pair and
direction. Only the two people of an accepted request may rate each other, also
after the carpool ends. Matches show the average once there are at least three
ratings (`MIN_RATINGS_SHOWN`), so nobody can tell who gave which. Ratings do not
change the match score.

Tests: `carpools/tests/test_ratings.py`.
