# Live map on Matches and Carpools

The Matches page and each carpool on My carpools show an OpenStreetMap map
with the campus and the rough areas people start from.

## Privacy

Home points never reach the browser exactly. `matching/map.py`:

- `approximate(lat, lng)` rounds to two decimal places (about 1.1 km).
- Areas are drawn as circles of `AREA_RADIUS_M` (1500 m), never pins.
- People without a home location are left off.
- A member without a campus gets `"campus": null`; the map still shows their area.

## Files

| File | Role |
| --- | --- |
| `matching/map.py` | `match_map(member, matches)` and `carpool_map(member, carpool)` build the JSON |
| `static/js/area-map.js` | Draws every `<div class="map" data-map="ID">` from the `<script id="ID">` that `json_script` made |
| `static/vendor/leaflet/` | Leaflet 1.9.4 (BSD-2-Clause), served from our own static files |
| `matching/templates/matching/_match_card.html` | One match card, with `data-person` so hovering it highlights the circle |

## Map data

```json
{"campus": {"name": "North Oshawa", "point": [43.94, -78.9]},
 "me": [43.71, -79.4],
 "people": [{"id": 7, "name": "Priya", "point": [43.72, -79.39], "score": 72}],
 "radius": 1500}
```

Carpool maps use `"role": "driver"` or `"rider"` in place of `score`, and leave
out the viewer.

## Tiles

Tiles come from `tile.openstreetmap.org` with the required attribution. For
heavy traffic, switch the URL in `area-map.js` to a tile provider with a plan
that allows it.

## Tests

`matching/tests/test_map.py`: rounding, no exact points in the JSON, people
without homes left off, no campus point for a member without a campus,
carpool maps exclude the viewer, and both pages include their maps.
