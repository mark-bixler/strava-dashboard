#!/usr/bin/env python3
"""
app.py
"""

__author__ = "Mark Bixler"
__version__ = "0.1.0"
__license__ = "MIT"

import pandas as pd
import requests
import time
import json
import datetime
import os
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading

from pandas import json_normalize
from keys import CLIENT_ID, CLIENT_SECRET
from math import floor

class OAuthCallbackHandler(BaseHTTPRequestHandler):
    """Handle the OAuth callback from Strava"""
    
    authorization_code = None
    
    def do_GET(self):
        """Handle GET request from Strava redirect"""
        # Parse the URL to get the authorization code
        parsed_url = urlparse(self.path)
        params = parse_qs(parsed_url.query)
        
        if 'code' in params:
            OAuthCallbackHandler.authorization_code = params['code'][0]
            
            # Send success response to browser
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            success_html = """
            <html>
            <head><title>Strava Authorization Successful</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1 style="color: #FC4C02;">✓ Authorization Successful!</h1>
                <p>You can close this window and return to the terminal.</p>
                <p style="color: #666; margin-top: 30px;">Fetching your Strava activities...</p>
            </body>
            </html>
            """
            self.wfile.write(success_html.encode())
        else:
            # Send error response
            self.send_response(400)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            error_html = """
            <html>
            <head><title>Authorization Failed</title></head>
            <body style="font-family: Arial, sans-serif; text-align: center; padding: 50px;">
                <h1 style="color: #dc3545;">✗ Authorization Failed</h1>
                <p>No authorization code received. Please try again.</p>
            </body>
            </html>
            """
            self.wfile.write(error_html.encode())
    
    def log_message(self, format, *args):
        """Suppress server log messages"""
        pass

def get_authorization_code():
    """
    Open browser for user to authorize and automatically capture the code.
    Runs a local server to catch the OAuth callback.
    """
    PORT = 8000
    REDIRECT_URI = f"http://localhost:{PORT}/exchange_token"
    
    auth_url = (
        f"https://www.strava.com/oauth/authorize?"
        f"client_id={CLIENT_ID}&"
        f"response_type=code&"
        f"redirect_uri={REDIRECT_URI}&"
        f"approval_prompt=force&"
        f"scope=activity:read_all"
    )
    
    print("\n" + "="*70)
    print("STRAVA AUTHORIZATION REQUIRED")
    print("="*70)
    print("\nOpening your browser for Strava authorization...")
    print("Click 'Authorize' and you'll be redirected back automatically.")
    print("="*70 + "\n")
    
    # Start local server to catch the callback
    server = HTTPServer(('localhost', PORT), OAuthCallbackHandler)
    
    # Open browser automatically
    webbrowser.open(auth_url)
    
    print("Waiting for authorization...")
    
    # Handle one request (the callback)
    server.handle_request()
    
    return OAuthCallbackHandler.authorization_code

def authenticate():
    """
    Authenticate with Strava and get initial tokens.
    Only needs to be run if strava_tokens.json doesn't exist.
    """
    print("\nAuthenticating with Strava...")
    
    # Get fresh authorization code from user
    auth_code = get_authorization_code()
    
    if not auth_code:
        print("No authorization code provided.")
        return None
    
    response = requests.post(
        url='https://www.strava.com/oauth/token',
        data={
            'client_id': CLIENT_ID,
            'client_secret': CLIENT_SECRET,
            'code': auth_code,
            'grant_type': 'authorization_code'
        }
    )
    
    if response.status_code != 200:
        print(f"\nAuthentication failed: {response.status_code}")
        print(response.json())
        print("\nThe code may have expired. Please try running the app again.")
        return None
    
    strava_tokens = response.json()
    
    # Save tokens to file
    with open('strava_tokens.json', 'w') as outfile:
        json.dump(strava_tokens, outfile)
    
    print("\n✓ Authentication successful! Tokens saved.\n")
    return strava_tokens

def main():
    # Get the tokens from file to connect to Strava
    print("Getting strava tokens...")
    
    # Check if tokens file exists, if not authenticate
    if not os.path.exists('strava_tokens.json'):
        print("No existing tokens found. Running authentication...")
        strava_tokens = authenticate()
        if strava_tokens is None:
            print("Authentication failed. Please check your credentials in keys.py")
            return
    else:
        with open('strava_tokens.json') as json_file:
            strava_tokens = json.load(json_file)
        
        # Check if token is expired
        if strava_tokens.get('expires_at', 0) < time.time():
            print("Access token expired. Refreshing...")
            response = requests.post(
                url='https://www.strava.com/oauth/token',
                data={
                    'client_id': CLIENT_ID,
                    'client_secret': CLIENT_SECRET,
                    'grant_type': 'refresh_token',
                    'refresh_token': strava_tokens['refresh_token']
                }
            )
            
            if response.status_code == 200:
                strava_tokens = response.json()
                # Save refreshed tokens
                with open('strava_tokens.json', 'w') as outfile:
                    json.dump(strava_tokens, outfile)
                print("✓ Token refreshed successfully!")
            else:
                print(f"Failed to refresh token: {response.json()}")
                print("Running authentication again...")
                strava_tokens = authenticate()
                if strava_tokens is None:
                    return

    # Check for expired token
    if strava_tokens['expires_at'] < time.time():
      # Refresh Token
      print("Refreshing Tokens")
      response = requests.post(
            url = 'https://www.strava.com/oauth/token',
            data = {
                'client_id': [CLIENT_ID],
                'client_secret': [CLIENT_SECRET],
                'grant_type': 'refresh_token',
                'refresh_token': strava_tokens['refresh_token']
                })
            
      new_strava_tokens = response.json

      with open('strava_tokens.json', 'w') as outfile:
        json.dump(new_strava_tokens, outfile)
      
      strava_tokens = new_strava_tokens

    # Loop through all activities
    page = 1
    url = "https://www.strava.com/api/v3/activities"
    access_token = strava_tokens['access_token']

    activities = pd.DataFrame(columns= [
      "date", 
      "name",
      "type",
      "distance",
      "moving_time",
      "pace",
      "average_speed", 
      "total_elevation_gain"
    ])

    while True:

      # Get first page of activities from Strava with all fields
      print(f"Getting Data...{page}")
      r = requests.get(url + '?access_token=' + access_token + '&per_page=200' \
        + '&page=' + str(page))
      r = r.json()

      if (not r):
        break

      for x in range(len(r)):
        if(
          r[x]['type'] == 'Run' and 
          5400 <= r[x]['distance'] <= 5800 and 
          110 <= r[x]['total_elevation_gain'] <= 130 and
          "Counter".lower() not in (r[x]['name']).lower()
          ):
          
          # Convert Date to Readable Format
          date = datetime.datetime.strptime(
            r[x]['start_date_local'],"%Y-%m-%dT%H:%M:%SZ")
          date_format = "%m-%d-%Y"

          # Convert AVG Speed to PACE
          sec_mile = 1609.344 / r[x]['average_speed']
          min_mile = sec_mile / 60
          minutes = floor(min_mile)
          seconds = floor(round(sec_mile % 60))
          
          # Solving for Correct PACE Formatting
          if(seconds == 60):
            seconds = 0
            minutes = minutes + 1

          # Store all values
          activities.loc[x + (page-1)*200,'date'] = date.strftime(date_format)
          activities.loc[x + (page-1)*200,'name'] = r[x]['name']
          activities.loc[x + (page-1)*200,'type'] = r[x]['type']
          activities.loc[x + (page-1)*200,'distance'] = \
            round((r[x]['distance']/1609),2)
          activities.loc[x + (page-1)*200,'moving_time'] = \
            str(datetime.timedelta(seconds=r[x]['moving_time']))
          activities.loc[x + (page-1)*200,'pace'] = \
            ("%d:%02d" % (minutes, seconds))
          activities.loc[x + (page-1)*200,'average_speed'] = \
            r[x]['average_speed']
          activities.loc[x + (page-1)*200,'total_elevation_gain'] = \
            round(r[x]['total_elevation_gain']*3.281)

      # Get Next Page
      page += 1

    # Export to CSV
    activities.to_csv('strava_activities.csv')
    print(f"\nExported {len(activities)} activities to strava_activities.csv")
    print("\nTokens saved for future use. Run the app again without re-authorizing!")


if __name__ == "__main__":
    """ This is executed when run from the command line """
    main()