#!/usr/bin/env python3
"""
webapp.py - Flask web application for Strava running analytics

Features:
- Weekly mileage summary with daily breakdown
- Filter runs by distance range
- View runs sorted by pace, heart rate, or distance
"""

from flask import Flask, request, redirect, session, render_template_string, send_file, jsonify
import requests
import pandas as pd
import json
import datetime
from math import floor
from keys import CLIENT_ID, CLIENT_SECRET
from collections import defaultdict
import secrets
import os
import time

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Use the webapp's callback URL (you'd set this in Strava API settings)
REDIRECT_URI = "http://localhost:5000/callback"
TOKENS_FILE = "strava_tokens.json"

HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Strava Running Analytics</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            max-width: 900px;
            margin: 50px auto;
            padding: 20px;
            text-align: center;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            background: white;
            border-radius: 15px;
            padding: 40px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        }
        .button {
            background-color: #FC4C02;
            color: white;
            padding: 15px 40px;
            border: none;
            border-radius: 8px;
            font-size: 18px;
            font-weight: bold;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            margin-top: 20px;
            transition: all 0.3s;
        }
        .button:hover {
            background-color: #E34402;
            transform: translateY(-2px);
            box-shadow: 0 5px 15px rgba(252,76,2,0.3);
        }
        h1 { 
            color: #FC4C02; 
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #666;
            font-size: 1.2em;
            margin-bottom: 30px;
        }
        .features {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin: 30px 0;
            text-align: left;
        }
        .feature {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid #FC4C02;
        }
        .feature h3 {
            color: #333;
            margin-top: 0;
        }
        .feature ul {
            color: #666;
            line-height: 1.8;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🏃 Strava Running Analytics</h1>
        <p class="subtitle">Visualize your running progress</p>
        
        <div class="features">
            <div class="feature">
                <h3>📊 Weekly Summary</h3>
                <ul>
                    <li>Daily mileage breakdown</li>
                    <li>Weekly totals</li>
                    <li>Track your consistency</li>
                </ul>
            </div>
            <div class="feature">
                <h3>🔍 Smart Filter</h3>
                <ul>
                    <li>Filter by distance range</li>
                    <li>Sort by pace or heart rate</li>
                    <li>Analyze specific runs</li>
                </ul>
            </div>
        </div>
        
        <a href="/authorize" class="button">Connect with Strava</a>
    </div>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Running Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #f5f7fa;
            padding: 20px;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 15px;
            margin-bottom: 30px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.1);
        }
        .header h1 { font-size: 2em; margin-bottom: 5px; }
        .header p { opacity: 0.9; }
        
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            background: white;
            padding: 10px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        .tab {
            padding: 12px 30px;
            background: #f8f9fa;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 500;
            transition: all 0.3s;
        }
        .tab:hover { background: #e9ecef; }
        .tab.active {
            background: #FC4C02;
            color: white;
        }
        
        .tab-content {
            display: none;
            background: white;
            padding: 30px;
            border-radius: 15px;
            box-shadow: 0 5px 20px rgba(0,0,0,0.05);
        }
        .tab-content.active { display: block; }
        
        /* Weekly Summary Styles */
        .week-section {
            margin-bottom: 30px;
            border: 1px solid #e9ecef;
            border-radius: 10px;
            overflow: hidden;
        }
        .week-header {
            background: #667eea;
            color: white;
            padding: 15px 20px;
            font-weight: bold;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .week-total {
            font-size: 1.2em;
        }
        .days-grid {
            display: grid;
            grid-template-columns: repeat(7, 1fr);
            gap: 1px;
            background: #e9ecef;
        }
        .day-cell {
            background: white;
            padding: 15px;
            text-align: center;
        }
        .day-name {
            font-size: 0.85em;
            color: #666;
            margin-bottom: 5px;
        }
        .day-date {
            font-size: 0.9em;
            color: #999;
            margin-bottom: 8px;
        }
        .day-mileage {
            font-size: 1.3em;
            font-weight: bold;
            color: #FC4C02;
        }
        .day-empty {
            color: #ccc;
        }
        
        /* Filter Styles */
        .filter-controls {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 25px;
        }
        .filter-row {
            display: flex;
            gap: 15px;
            align-items: center;
            flex-wrap: wrap;
        }
        .filter-group {
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .filter-group label {
            font-weight: 500;
            color: #333;
        }
        .filter-group input, .filter-group select {
            padding: 8px 12px;
            border: 2px solid #e9ecef;
            border-radius: 6px;
            font-size: 14px;
        }
        .filter-button {
            background: #FC4C02;
            color: white;
            padding: 8px 20px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-weight: 500;
            transition: all 0.3s;
        }
        .filter-button:hover {
            background: #E34402;
        }
        
        /* Results Table */
        .results-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        .results-table th {
            background: #667eea;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 500;
        }
        .results-table td {
            padding: 12px;
            border-bottom: 1px solid #e9ecef;
        }
        .results-table tr:hover {
            background: #f8f9fa;
        }
        .run-name {
            color: #FC4C02;
            font-weight: 500;
        }
        
        .download-btn {
            background: #28a745;
            color: white;
            padding: 10px 25px;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            text-decoration: none;
            display: inline-block;
            margin-top: 20px;
        }
        .download-btn:hover {
            background: #218838;
        }
        
        .stats-summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
        }
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .stat-label {
            font-size: 0.9em;
            opacity: 0.9;
        }
    </style>
</head>
<body>
    <div class="header">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <h1>🏃 Your Running Dashboard</h1>
                <p>{{ total_runs }} total runs • {{ total_miles }} miles</p>
            </div>
            <a href="/logout" style="background: rgba(255,255,255,0.2); color: white; padding: 10px 20px; border-radius: 5px; text-decoration: none; font-size: 14px;">
                🔓 Disconnect
            </a>
        </div>
    </div>
    
    <div class="tabs">
        <button class="tab active" onclick="showTab('weekly')">Weekly Summary</button>
        <button class="tab" onclick="showTab('filter')">Filter Runs</button>
    </div>
    
    <!-- Weekly Summary Tab -->
    <div id="weekly-tab" class="tab-content active">
        <h2 style="margin-bottom: 20px;">Weekly Mileage Breakdown</h2>
        {{ weekly_html|safe }}
    </div>
    
    <!-- Filter Tab -->
    <div id="filter-tab" class="tab-content">
        <h2 style="margin-bottom: 20px;">Filter & Analyze Runs</h2>
        
        <div class="filter-controls">
            <form id="filterForm" onsubmit="applyFilter(); return false;">
                <div class="filter-row">
                    <div class="filter-group">
                        <label>Distance Range (miles):</label>
                        <input type="number" id="minDist" step="0.1" value="0" min="0" style="width: 80px;">
                        <span>to</span>
                        <input type="number" id="maxDist" step="0.1" value="100" min="0" style="width: 80px;">
                    </div>
                    <div class="filter-group">
                        <label>Sort by:</label>
                        <select id="sortBy">
                            <option value="pace">Pace (fastest first)</option>
                            <option value="pace_slowest">Pace (slowest first)</option>
                            <option value="distance">Distance (longest first)</option>
                            <option value="distance_shortest">Distance (shortest first)</option>
                            <option value="hr">Heart Rate (highest first)</option>
                            <option value="hr_lowest">Heart Rate (lowest first)</option>
                            <option value="date">Date (newest first)</option>
                        </select>
                    </div>
                    <button type="submit" class="filter-button">Apply Filter</button>
                </div>
            </form>
        </div>
        
        <div id="filterResults">
            <!-- Results will be loaded here -->
            <p style="text-align: center; color: #999; padding: 40px;">
                💡 <strong>Tip:</strong> Try filtering 0 to 100 miles first to see all your runs!<br>
                Then narrow down to specific distances (e.g., 3-4 miles for tempo runs)
            </p>
        </div>
    </div>
    
    <div style="text-align: center; margin-top: 30px;">
        <a href="/download_all" class="download-btn">📥 Download All Runs (CSV)</a>
    </div>
    
    <script>
        // Tab switching
        function showTab(tabName) {
            // Hide all tabs
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            
            // Show selected tab
            document.getElementById(tabName + '-tab').classList.add('active');
            event.target.classList.add('active');
        }
        
        // Filter functionality
        function applyFilter() {
            const minDist = document.getElementById('minDist').value;
            const maxDist = document.getElementById('maxDist').value;
            const sortBy = document.getElementById('sortBy').value;
            
            fetch(`/api/filter?min=${minDist}&max=${maxDist}&sort=${sortBy}`)
                .then(response => response.json())
                .then(data => {
                    displayResults(data);
                });
        }
        
        function displayResults(runs) {
            const container = document.getElementById('filterResults');
            
            if (runs.length === 0) {
                container.innerHTML = '<p style="text-align: center; color: #999; padding: 40px;">No runs found in this range</p>';
                return;
            }
            
            let html = '<div class="stats-summary">';
            html += `<div class="stat-card"><div class="stat-value">${runs.length}</div><div class="stat-label">Runs Found</div></div>`;
            
            const totalMiles = runs.reduce((sum, r) => sum + r.distance, 0).toFixed(2);
            html += `<div class="stat-card"><div class="stat-value">${totalMiles}</div><div class="stat-label">Total Miles</div></div>`;
            
            const avgPace = runs.reduce((sum, r) => sum + r.pace_seconds, 0) / runs.length;
            const avgMin = Math.floor(avgPace / 60);
            const avgSec = Math.floor(avgPace % 60);
            html += `<div class="stat-card"><div class="stat-value">${avgMin}:${avgSec.toString().padStart(2, '0')}</div><div class="stat-label">Avg Pace</div></div>`;
            
            html += '</div>';
            
            html += '<table class="results-table">';
            html += '<tr><th>Date</th><th>Name</th><th>Distance</th><th>Pace</th><th>Heart Rate</th><th>Elevation</th></tr>';
            
            runs.forEach(run => {
                html += '<tr>';
                html += `<td>${run.date}</td>`;
                html += `<td class="run-name">${run.name}</td>`;
                html += `<td>${run.distance} mi</td>`;
                html += `<td>${run.pace}/mi</td>`;
                html += `<td>${run.hr || 'N/A'} bpm</td>`;
                html += `<td>${run.elevation} ft</td>`;
                html += '</tr>';
            });
            
            html += '</table>';
            container.innerHTML = html;
        }
    </script>
</body>
</html>
"""

def load_tokens():
    """Load tokens from file if they exist"""
    if os.path.exists(TOKENS_FILE):
        with open(TOKENS_FILE, 'r') as f:
            return json.load(f)
    return None

def save_tokens(tokens):
    """Save tokens to file"""
    with open(TOKENS_FILE, 'w') as f:
        json.dump(tokens, f)

def refresh_access_token(refresh_token):
    """Refresh the access token using the refresh token"""
    response = requests.post(
        url='https://www.strava.com/oauth/token',
        data={
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'grant_type': 'refresh_token',
            'refresh_token': refresh_token
        }
    )
    
    if response.status_code == 200:
        return response.json()
    return None

def get_valid_access_token():
    """Get a valid access token, refreshing if necessary"""
    tokens = load_tokens()
    
    if not tokens:
        return None
    
    # Check if token is expired (with 5 minute buffer)
    if tokens.get('expires_at', 0) < time.time() + 300:
        print("Access token expired, refreshing...")
        new_tokens = refresh_access_token(tokens['refresh_token'])
        if new_tokens:
            save_tokens(new_tokens)
            return new_tokens['access_token']
        return None
    
    return tokens['access_token']

@app.route('/')
def home():
    """Home page - check if already authorized"""
    access_token = get_valid_access_token()
    
    if access_token:
        # Already authorized, go straight to dashboard
        print("Found valid tokens, loading dashboard...")
        session['access_token'] = access_token
        
        # Fetch all running activities
        all_runs = fetch_all_runs(access_token)
        print(f"📊 Fetched {len(all_runs)} runs from Strava")
        session['all_runs'] = all_runs
        print(f"✅ Stored {len(session['all_runs'])} runs in session")
        
        # Generate weekly summary
        weekly_html = generate_weekly_summary(all_runs)
        
        # Calculate totals
        total_runs = len(all_runs)
        total_miles = sum(run['distance'] for run in all_runs)
        
        return render_template_string(
            DASHBOARD_TEMPLATE, 
            weekly_html=weekly_html,
            total_runs=total_runs,
            total_miles=f"{total_miles:.1f}"
        )
    
    # No valid tokens, show authorization page
    return render_template_string(HOME_TEMPLATE)

@app.route('/authorize')
def authorize():
    """Redirect user to Strava authorization page"""
    auth_url = (
        f"https://www.strava.com/oauth/authorize?"
        f"client_id={CLIENT_ID}&"
        f"response_type=code&"
        f"redirect_uri={REDIRECT_URI}&"
        f"approval_prompt=force&"
        f"scope=activity:read_all"
    )
    return redirect(auth_url)

@app.route('/callback')
def callback():
    """Handle OAuth callback from Strava"""
    code = request.args.get('code')
    
    if not code:
        return "Authorization failed - no code received", 400
    
    # Exchange code for access token
    response = requests.post(
        url='https://www.strava.com/oauth/token',
        data={
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'code': code,
            'grant_type': 'authorization_code'
        }
    )
    
    if response.status_code != 200:
        return f"Authentication failed: {response.json()}", 400
    
    tokens = response.json()
    
    # Save tokens to file for future use
    save_tokens(tokens)
    print(f"Tokens saved! Access token expires at: {datetime.datetime.fromtimestamp(tokens['expires_at'])}")
    
    session['access_token'] = tokens['access_token']
    
    # Fetch all running activities
    all_runs = fetch_all_runs(tokens['access_token'])
    
    # Save to session
    session['all_runs'] = all_runs
    
    # Generate weekly summary
    weekly_html = generate_weekly_summary(all_runs)
    
    # Calculate totals
    total_runs = len(all_runs)
    total_miles = sum(run['distance'] for run in all_runs)
    
    return render_template_string(
        DASHBOARD_TEMPLATE, 
        weekly_html=weekly_html,
        total_runs=total_runs,
        total_miles=f"{total_miles:.1f}"
    )

@app.route('/api/filter')
def api_filter():
    """API endpoint for filtering runs"""
    if 'all_runs' not in session:
        print("⚠️  No all_runs in session, fetching fresh data...")
        access_token = get_valid_access_token()
        if access_token:
            all_runs = fetch_all_runs(access_token)
            session['all_runs'] = all_runs
            print(f"✅ Fetched {len(all_runs)} runs")
        else:
            return jsonify([])
    
    min_dist = float(request.args.get('min', 0))
    max_dist = float(request.args.get('max', 100))
    sort_by = request.args.get('sort', 'pace')
    
    print(f"🔍 Filtering: {min_dist} - {max_dist} miles, sort: {sort_by}")
    print(f"📊 Total runs in session: {len(session['all_runs'])}")
    
    # Filter runs by distance
    filtered = [r for r in session['all_runs'] 
                if min_dist <= r['distance'] <= max_dist]
    
    print(f"✅ Found {len(filtered)} runs in range")
    
    # Sort runs
    if sort_by == 'pace':
        filtered.sort(key=lambda x: x['pace_seconds'])
    elif sort_by == 'pace_slowest':
        filtered.sort(key=lambda x: x['pace_seconds'], reverse=True)
    elif sort_by == 'distance':
        filtered.sort(key=lambda x: x['distance'], reverse=True)
    elif sort_by == 'distance_shortest':
        filtered.sort(key=lambda x: x['distance'])
    elif sort_by == 'hr':
        filtered.sort(key=lambda x: x.get('hr', 0), reverse=True)
    elif sort_by == 'hr_lowest':
        filtered.sort(key=lambda x: x.get('hr', 999))
    elif sort_by == 'date':
        filtered.sort(key=lambda x: x['date_obj'], reverse=True)
    
    return jsonify(filtered)

@app.route('/download_all')
def download_all():
    """Download all runs as CSV"""
    if 'all_runs' not in session:
        return redirect('/')
    
    # Convert to DataFrame
    df = pd.DataFrame(session['all_runs'])
    df = df.drop(['pace_seconds', 'date_obj'], axis=1, errors='ignore')
    
    # Save CSV temporarily
    csv_path = '/tmp/strava_all_runs.csv'
    df.to_csv(csv_path, index=False)
    
    return send_file(
        csv_path,
        mimetype='text/csv',
        as_attachment=True,
        download_name='strava_all_runs.csv'
    )

@app.route('/logout')
def logout():
    """Logout and clear tokens"""
    # Remove tokens file
    if os.path.exists(TOKENS_FILE):
        os.remove(TOKENS_FILE)
        print("Tokens removed")
    
    # Clear session
    session.clear()
    
    # Redirect to home
    return redirect('/')

def fetch_all_runs(access_token):
    """Fetch all running activities from Strava"""
    page = 1
    url = "https://www.strava.com/api/v3/activities"
    all_runs = []
    
    while True:
        r = requests.get(
            url + '?access_token=' + access_token + 
            '&per_page=200&page=' + str(page)
        )
        data = r.json()
        
        if not data:
            break
        
        for activity in data:
            if activity['type'] != 'Run':
                continue
            
            # Convert date
            date_obj = datetime.datetime.strptime(
                activity['start_date_local'], "%Y-%m-%dT%H:%M:%SZ")
            
            # Calculate pace
            distance_miles = activity['distance'] / 1609.344
            if distance_miles > 0:
                sec_mile = activity['moving_time'] / distance_miles
                minutes = floor(sec_mile / 60)
                seconds = floor(sec_mile % 60)
                if seconds == 60:
                    seconds = 0
                    minutes += 1
                pace_str = f"{minutes}:{seconds:02d}"
            else:
                pace_str = "N/A"
                sec_mile = 9999
            
            run_data = {
                'date': date_obj.strftime("%m/%d/%Y"),
                'date_obj': date_obj.isoformat(),
                'name': activity['name'],
                'distance': round(distance_miles, 2),
                'pace': pace_str,
                'pace_seconds': sec_mile,
                'hr': activity.get('average_heartrate'),
                'elevation': round(activity.get('total_elevation_gain', 0) * 3.28084),
                'moving_time': str(datetime.timedelta(seconds=activity['moving_time']))
            }
            
            all_runs.append(run_data)
        
        page += 1
    
    return all_runs

def generate_weekly_summary(runs):
    """Generate HTML for weekly mileage summary"""
    if not runs:
        return "<p>No runs found</p>"
    
    # Organize runs by week
    weeks = defaultdict(lambda: defaultdict(float))
    
    for run in runs:
        date_obj = datetime.datetime.fromisoformat(run['date_obj'])
        # Get Monday of the week
        week_start = date_obj - datetime.timedelta(days=date_obj.weekday())
        week_key = week_start.strftime("%Y-%m-%d")
        day_key = date_obj.strftime("%Y-%m-%d")
        
        weeks[week_key][day_key] += run['distance']
    
    # Sort weeks (most recent first)
    sorted_weeks = sorted(weeks.items(), reverse=True)
    
    html = ""
    for week_start_str, days in sorted_weeks[:12]:  # Show last 12 weeks
        week_start = datetime.datetime.strptime(week_start_str, "%Y-%m-%d")
        week_end = week_start + datetime.timedelta(days=6)
        
        # Calculate weekly total
        week_total = sum(days.values())
        
        html += f'<div class="week-section">'
        html += f'<div class="week-header">'
        html += f'<span>Week of {week_start.strftime("%b %d, %Y")}</span>'
        html += f'<span class="week-total">{week_total:.1f} miles</span>'
        html += f'</div>'
        
        html += '<div class="days-grid">'
        
        # Generate 7 days
        for i in range(7):
            day = week_start + datetime.timedelta(days=i)
            day_key = day.strftime("%Y-%m-%d")
            mileage = days.get(day_key, 0)
            
            html += '<div class="day-cell">'
            html += f'<div class="day-name">{day.strftime("%a")}</div>'
            html += f'<div class="day-date">{day.strftime("%m/%d")}</div>'
            
            if mileage > 0:
                html += f'<div class="day-mileage">{mileage:.1f}</div>'
            else:
                html += '<div class="day-mileage day-empty">—</div>'
            
            html += '</div>'
        
        html += '</div></div>'
    
    return html

if __name__ == '__main__':
    import os
    
    # Check if running in Docker
    in_docker = os.path.exists('/.dockerenv')
    
    print("\n" + "="*70)
    print("Strava Running Analytics Web App")
    print("="*70)
    print("\n1. Make sure you've set the Authorization Callback Domain")
    print("   in your Strava API settings to: localhost")
    print("\n2. Open your browser to: http://localhost:5000")
    if in_docker:
        print("\n🐳 Running in Docker container")
    print("="*70 + "\n")
    
    # Bind to 0.0.0.0 for Docker, localhost for local
    host = '0.0.0.0' if in_docker else '127.0.0.1'
    debug = not in_docker
    
    app.run(host=host, port=5000, debug=debug)

