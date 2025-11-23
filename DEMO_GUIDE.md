# Demo Guide - Running the Web App

## Quick Start

1. **Make sure you're set up:**
   ```bash
   cd /Users/bix/Projects/strava-dashboard
   pip install -r requirements.txt
   ```

2. **Update Strava API settings:**
   - Go to https://www.strava.com/settings/api
   - Under "Authorization Callback Domain", add: `localhost`
   - Save changes

3. **Run the web app:**
   ```bash
   python webapp.py
   ```

4. **Open your browser:**
   - Navigate to http://localhost:5000
   - Click "Connect with Strava"
   - Authorize the app
   - You'll be redirected to your dashboard!

---

## What You'll See

### Home Page
- Clean, modern landing page
- Two feature cards explaining the functionality
- Big orange "Connect with Strava" button

### After Authorization → Dashboard

#### Tab 1: Weekly Summary
- Header showing total runs and miles
- Last 12 weeks displayed as calendar grids
- Each week shows:
  - Monday through Sunday
  - Miles run each day (or "—" for rest days)
  - Weekly total in header

**Try scrolling** to see your running consistency over time!

#### Tab 2: Filter Runs
- **Filter controls** at top:
  - Distance range inputs (try: 3 to 4 miles)
  - Sort dropdown (try different options)
  - Apply Filter button

- **Results section** shows:
  - Summary stats (# of runs, total miles, avg pace)
  - Detailed table with all matching runs
  - Sortable by your chosen criteria

**Try this:**
1. Set distance: 3.0 to 4.0 miles
2. Sort by: "Pace (fastest first)"
3. Click "Apply Filter"
4. See your fastest 5K-ish runs!

### Download Feature
- Green "Download All Runs" button at bottom
- Downloads CSV with all your running data

---

## Sample Queries to Try

1. **Find your tempo runs:**
   - Distance: 3-6 miles
   - Sort by: Pace (fastest first)

2. **Review long runs:**
   - Distance: 10-15 miles
   - Sort by: Date (newest first)

3. **Easy run analysis:**
   - Distance: 3-8 miles
   - Sort by: Heart Rate (lowest first)

4. **Track a specific route:**
   - Distance: Your route distance ± 0.2 miles
   - Sort by: Date

---

## Troubleshooting

**Browser doesn't open?**
- Manually go to http://localhost:5000

**"Authorization failed" error?**
- Make sure `localhost` is in your Strava API settings
- Check that CLIENT_ID and CLIENT_SECRET are correct in keys.py

**No runs showing?**
- Make sure you have runs logged in Strava
- Only "Run" activities are included (not Walk, Bike, etc.)

**Filter returns no results?**
- Widen your distance range
- Check that you have runs in that range on Strava

---

## Stopping the Server

Press `Ctrl+C` in the terminal to stop the Flask server.

---

## Next Steps

- Customize the filter criteria in the code
- Add more sort options
- Export specific filtered results
- Deploy to a web server for public access!

