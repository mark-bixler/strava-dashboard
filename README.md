# Strava Dashboard

A Python tool to fetch and filter Strava running activities based on specific criteria.

## Setup

### Option 1: Docker (Recommended) 🐳

**One command to run:**
```bash
docker-compose up -d
```

Then visit http://localhost:5000

See [DOCKER_QUICKSTART.md](DOCKER_QUICKSTART.md) for details.

### Option 2: Local Python

1. **Create a virtual environment and install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Set up Strava API credentials:**
   - Go to https://www.strava.com/settings/api
   - Create an application if you haven't already
   - **IMPORTANT:** Set the "Authorization Callback Domain" to `localhost` in your Strava API settings
   - Create a `keys.py` file with your `CLIENT_ID` and `CLIENT_SECRET`:
     ```python
     CLIENT_ID = "your_client_id"
     CLIENT_SECRET = "your_client_secret"
     ```

## Usage

**Simply run:**
```bash
python app.py
```

**First time:**
1. Browser opens for Strava authorization
2. Click "Authorize"
3. Automatically redirected back
4. Tokens saved to `strava_tokens.json`

**Every time after:**
- No authorization needed!
- App uses saved refresh token
- Automatically refreshes if expired
- Just fetches your activities

The script will fetch and filter your activities and export to `strava_activities.csv`.

**Note:** Tokens are saved locally and reused. You only need to authorize once!

## Web Application

The web app (`webapp.py`) provides a beautiful dashboard with:

### Features:
1. **📊 Weekly Summary Tab**
   - Visual calendar showing daily mileage
   - Weekly totals for last 12 weeks
   - Track your running consistency

2. **🔍 Filter Tab**
   - Filter runs by distance range (e.g., 3-4 miles)
   - Sort by pace, heart rate, or distance
   - View detailed stats for filtered runs
   - Download results as CSV

3. **🔄 Automatic Token Refresh**
   - Authorize once, use forever
   - Tokens automatically refresh when expired
   - No need to re-authorize each time

### Running the Web App:

```bash
pip install flask
python webapp.py
```

Then visit http://localhost:5000 in your browser.

**First time:** You'll see "Connect with Strava" button - click it to authorize.

**Every time after:** Dashboard loads immediately - no re-authorization needed!

**To disconnect:** Click the "Disconnect" button in the dashboard header.

**For production deployment:**
- Update `REDIRECT_URI` in `webapp.py` to your domain
- Add your domain to Strava's Authorization Callback Domain
- Use a production WSGI server (gunicorn, etc.)

## Filtering Criteria

- Type: Run
- Distance: Between 5400m - 5800m (approximately 3.35 - 3.6 miles)
- Elevation Gain: Between 110m - 130m (approximately 361 - 427 feet)
- Excludes activities with "Counter" in the name

## Guides Used

<http://www.hainke.ca/index.php/2018/08/23/using-the-strava-api-to-retrieve-activity-data/>

<https://medium.com/swlh/using-python-to-connect-to-stravas-api-and-analyse-your-activities-dummies-guide-5f49727aac86>
