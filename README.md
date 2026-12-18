# Nest Box Occupancy Streaks

Calculate each box’s occupied share of surveyed dates and its longest uninterrupted occupied streak, accounting for missing visits.

![Sample run from Nest Box Occupancy Streaks](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Use one record per listed box and at most one visit per date. Enter ISO dates and mark visits as `occupied`, `empty`, or `unknown`. The percentage uses visits with a known result. Both unvisited days and unknown results break a streak. Unvisited days count absent dates between the first and last logged visits. Ties in the longest observed streak report the earliest run.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.

## Report field `latest_streaks`

Show consecutive occupied days ending at each box’s latest visit. Unknown or skipped days break the streak. JSON input supports UTF-8 with or without a byte order mark.
