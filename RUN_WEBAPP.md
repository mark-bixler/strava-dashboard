# Quick Test Instructions

## Run the webapp:

```bash
cd /Users/bix/Projects/strava-dashboard
python webapp.py
```

## Then:

1. Open http://localhost:5000 in your browser
2. You should see your dashboard immediately (no authorization needed!)
3. Click on the "Filter Runs" tab
4. Keep the defaults: 0 to 100 miles
5. Click "Apply Filter"

## Expected Result:

You should see approximately 18 runs displayed with:
- Summary stats at top (18 runs, total miles, avg pace)
- Table with all your runs

## If you see "No runs found":

Check the terminal output for debug messages like:
- `📊 Fetched X runs from Strava`
- `✅ Stored X runs in session`
- `🔍 Filtering: 0.0 - 100.0 miles`
- `📊 Total runs in session: X`
- `✅ Found X runs in range`

## Then try:

1. Different distance ranges:
   - 2 to 7 miles (should show all)
   - 3 to 4 miles (should show ~6 runs)
   - 5 to 7 miles (should show ~2 runs)

2. Different sort options:
   - Pace (fastest first) - see your speedwork
   - Distance (longest first) - see your long runs
   - Date (newest first) - chronological order

