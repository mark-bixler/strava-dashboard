# Strava Running Analytics - Features

## 📊 Weekly Summary View

The weekly summary provides a beautiful calendar-style visualization of your running habits:

- **7-day grid layout** - See each week at a glance (Monday-Sunday)
- **Daily mileage totals** - Exact miles run each day
- **Weekly totals** - Sum of all runs for the week
- **12-week history** - Track your progress over time
- **Visual consistency tracking** - Quickly spot rest days and high-volume weeks

### Example Weekly View:
```
Week of Nov 18, 2024                    15.3 miles
┌──────┬──────┬──────┬──────┬──────┬──────┬──────┐
│ Mon  │ Tue  │ Wed  │ Thu  │ Fri  │ Sat  │ Sun  │
│11/18 │11/19 │11/20 │11/21 │11/22 │11/23 │11/24 │
│ 3.5  │  —   │ 5.2  │  —   │ 3.1  │  —   │ 3.5  │
└──────┴──────┴──────┴──────┴──────┴──────┴──────┘
```

---

## 🔍 Filter & Analysis View

The filter tab allows you to drill down into specific types of runs:

### Filter Options:
- **Distance Range**: Set min/max miles (e.g., 3-4 miles for tempo runs)
- **Sort Options**:
  - Pace (fastest/slowest first)
  - Distance (longest/shortest first)
  - Heart Rate (highest/lowest first)
  - Date (newest first)

### Results Display:
For each filtered run, you see:
- Date
- Run name
- Distance (miles)
- Pace (min/mile)
- Average heart rate
- Elevation gain

### Summary Statistics:
- Total runs in range
- Total miles
- Average pace

### Use Cases:

**Example 1: Find your fastest 5Ks**
- Filter: 3.0 - 3.2 miles
- Sort: Pace (fastest first)
- Result: See all your parkrun/5K efforts ranked by speed

**Example 2: Compare long runs**
- Filter: 10 - 15 miles
- Sort: Heart Rate (lowest first)
- Result: Find which long runs you ran most efficiently

**Example 3: Track progression on specific route**
- Filter: 3.3 - 3.6 miles (your neighborhood loop)
- Sort: Date (newest first)
- Result: See how your pace has improved on the same route

---

## 💾 Export Features

- **Download All Runs**: Export complete running history as CSV
- **Filter-specific exports**: Download just the filtered results
- Perfect for:
  - Further analysis in Excel/Google Sheets
  - Training log review
  - Coach/trainer sharing

---

## 🎨 Design Features

- **Modern, clean interface** with gradient accents
- **Responsive layout** works on desktop and mobile
- **Tab-based navigation** for easy switching between views
- **Color-coded elements** (Strava orange for key metrics)
- **Smooth interactions** with hover effects and transitions

---

## 🔐 Privacy & Security

- OAuth 2.0 secure authentication
- No data stored on server (session-based only)
- Activities fetched fresh each time
- No third-party tracking or analytics

