# Hong Kong Pet Bus Map

Interactive map of Hong Kong's scheduled dog-friendly bus routes: KMB's Pet Bus tours PB1 to PB5, with stops, days and departure times.

Live: https://philipxjm.github.io/hk-pet-bus/

Unofficial. Data collected 3 Dec 2026 from KMB's announcement, KMB open data (stops) and KMB's timetable feed (weekend times). Route lines are road paths between stops computed with OSRM and are approximate. Always confirm times in KMB's App1933 when booking.

## Rebuild

`python3 src/build.py` writes `index.html` from `src/app.html` and `src/routes_raw.json`.
