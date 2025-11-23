# OAuth Flow Explanation

## Your Question: How does this work in a web app?

Great question! The key difference is **where the OAuth callback goes**.

## Current Implementation (CLI - `app.py`)

**The Flow:**
1. User runs `python app.py`
2. Script starts a **temporary local server** on `http://localhost:8000`
3. Opens browser to Strava authorization page
4. User clicks "Authorize"
5. Strava redirects to `http://localhost:8000/exchange_token?code=ABC123`
6. The local server catches this, extracts the code
7. Script exchanges code for access token
8. Fetches activities and creates CSV
9. Server shuts down

**Key Point:** The local server exists ONLY while the script runs. It's temporary.

---

## Web Application (Flask - `webapp.py`)

**The Flow:**
1. User visits your website (e.g., `https://yourapp.com`)
2. Clicks "Connect with Strava"
3. Redirects to Strava authorization page
4. User clicks "Authorize"
5. Strava redirects to `https://yourapp.com/callback?code=ABC123`
6. Your web server (always running) catches this
7. Exchanges code for access token
8. Fetches activities and presents results
9. User downloads CSV

**Key Point:** The web server is ALWAYS running. Users come to it.

---

## The Manual Step You Asked About

The "manual step" is the user clicking **"Authorize"** on Strava's page. This is:
- **Required by OAuth 2.0 security** - users must explicitly grant permission
- **Cannot be automated** - that would be a security vulnerability
- **The same in both CLI and web apps**

In a web app, this feels natural because:
- Users expect to click buttons on websites
- The redirect happens automatically in their browser
- They never see a terminal or paste anything

---

## Comparison

| Aspect | CLI (`app.py`) | Web App (`webapp.py`) |
|--------|----------------|----------------------|
| Server | Temporary (only during auth) | Permanent |
| User interaction | Run command → browser → auto-redirect | Click link → browser → auto-redirect |
| Deployment | Run on user's machine | Deployed on server |
| Authorization | Same OAuth flow | Same OAuth flow |
| Manual step | Click "Authorize" | Click "Authorize" |
| Code handling | Auto-captured by temp server | Auto-captured by web server |

---

## Why Both Versions?

- **`app.py`** - For personal use, running locally on your machine
- **`webapp.py`** - For deploying as a service that others can use

Both use the **exact same OAuth flow**, just with different callback handling!

---

## To Answer Your Original Question

> "If there is a manual step, how can I make a webapp?"

The manual step (clicking "Authorize") exists in **both** versions. But in a web app:
1. It feels natural (users click links all the time)
2. Everything else is automatic (the redirect, token exchange, etc.)
3. Users never copy/paste anything
4. It's the standard flow for OAuth (like "Sign in with Google")

**Every web app that uses OAuth has this same "manual step"** - the user authorizing the app. It's a feature, not a bug! 🔐

