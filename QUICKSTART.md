# Quick Start Guide

## 🚀 Get Running in 3 Steps

### Step 1: Configure Strava API

1. Go to https://www.strava.com/settings/api
2. Under "Authorization Callback Domain", enter: `localhost`
3. Note your **Client ID** and **Client Secret**
4. Make sure your `keys.py` has these values:
   ```python
   CLIENT_ID = "your_client_id"
   CLIENT_SECRET = "your_client_secret"
   ```

### Step 2: Install Dependencies

```bash
cd /Users/bix/Projects/strava-dashboard
pip install -r requirements.txt
```

This installs:
- Flask (web framework)
- Pandas (data processing)
- Requests (API calls)

### Step 3: Run the App

```bash
python webapp.py
```

You'll see:
```
======================================================================
Strava Activity Dashboard Web App
======================================================================

1. Make sure you've set the Authorization Callback Domain
   in your Strava API settings to: localhost

2. Open your browser to: http://localhost:5000
======================================================================

 * Running on http://127.0.0.1:5000
```

---

## 🎯 Using the App

### First Time Authorization

1. **Click "Connect with Strava"**
   - Your browser opens Strava's authorization page
   
2. **Click "Authorize"**
   - Grants the app permission to read your activities
   
3. **Auto-redirect to Dashboard**
   - You're immediately taken to your running dashboard

### Weekly Summary Tab

- See your last 12 weeks of running
- Each week shows Monday-Sunday mileage
- Weekly totals displayed
- Spot patterns in your training

### Filter Runs Tab

1. **Set Distance Range**
   - Example: 3.0 to 4.0 miles
   
2. **Choose Sort Option**
   - Pace, Heart Rate, Distance, or Date
   
3. **Click "Apply Filter"**
   - Results appear instantly
   - See summary stats and detailed table

4. **Download if Needed**
   - Export filtered results as CSV

---

## 💡 Quick Tips

**Find your fastest 5Ks:**
- Distance: 3.0 - 3.2 miles
- Sort: Pace (fastest first)

**Analyze long runs:**
- Distance: 10 - 15 miles
- Sort: Heart Rate (lowest first)

**Track a specific route:**
- Distance: Your route ± 0.2 miles
- Sort: Date (newest first)

**See weekly progress:**
- Stay on Weekly Summary tab
- Look for increasing mileage trends

---

## ⚡ That's It!

The app is ready to use. Enjoy analyzing your running data!

**Questions?** Check:
- `FEATURES.md` - Detailed feature descriptions
- `DEMO_GUIDE.md` - Complete walkthrough
- `README.md` - Full documentation

