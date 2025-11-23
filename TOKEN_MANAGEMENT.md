# Token Management Guide

## How Tokens Work

### What Gets Saved

When you authorize with Strava, you receive:
1. **Access Token** - Used for API calls (expires in ~6 hours)
2. **Refresh Token** - Used to get new access tokens (lasts longer)
3. **Expires At** - Timestamp when access token expires

All three are saved to `strava_tokens.json` (which is gitignored).

---

## Authorization Flow

### First Time (No Tokens)

1. Run `python app.py` or `python webapp.py`
2. Browser opens to Strava
3. You click "Authorize"
4. App receives authorization code
5. Exchanges code for tokens
6. **Saves tokens to `strava_tokens.json`**

### Subsequent Runs (Tokens Exist)

1. Run `python app.py` or `python webapp.py`
2. App loads `strava_tokens.json`
3. Checks if access token is expired
4. **If expired:** Uses refresh token to get new access token
5. **If valid:** Uses existing access token
6. **No browser opens, no authorization needed!**

---

## Token Files

### `strava_tokens.json` Structure

```json
{
  "access_token": "abc123...",
  "refresh_token": "def456...",
  "expires_at": 1732400000,
  "expires_in": 21600
}
```

### Location

- Saved in project root: `/Users/bix/Projects/strava-dashboard/strava_tokens.json`
- **Gitignored** - Won't be committed to version control
- **Persistent** - Survives between runs

---

## CLI App (`app.py`)

### Token Lifecycle

✅ **First run:** Authorize → Save tokens  
✅ **Second run:** Load tokens → Use them (no authorization!)  
✅ **If expired:** Auto-refresh → Save new tokens  
✅ **Tokens persist** between runs

### Manual Token Management

**To re-authorize (start fresh):**
```bash
rm strava_tokens.json
python app.py
```

**To check token status:**
```bash
cat strava_tokens.json | python -m json.tool
```

---

## Web App (`webapp.py`)

### Token Lifecycle

✅ **First visit:** Shows "Connect with Strava" button  
✅ **Click button:** Authorize → Save tokens  
✅ **Subsequent visits:** Auto-loads dashboard (no button!)  
✅ **If expired:** Auto-refreshes in background  
✅ **Tokens persist** between server restarts

### Manual Token Management

**To disconnect:**
- Click "Disconnect" button in dashboard header
- Or delete: `rm strava_tokens.json`

**To force re-authorization:**
```bash
rm strava_tokens.json
# Then visit http://localhost:5000
```

---

## Token Expiration

### Access Token
- **Lifespan:** ~6 hours
- **What happens when expired:** Auto-refreshed using refresh token
- **User impact:** None (handled automatically)

### Refresh Token
- **Lifespan:** Much longer (weeks/months)
- **What happens when expired:** Need to re-authorize
- **User impact:** Rare - will see authorization screen again

---

## Security Notes

### ✅ Safe Practices

- Tokens stored in gitignored file
- Never commit `strava_tokens.json` to git
- File only readable by you (filesystem permissions)
- Tokens only valid for YOUR Strava account

### 🔒 Token Permissions

The tokens have these scopes:
- `activity:read_all` - Read all your activities

**What they CANNOT do:**
- ❌ Post activities
- ❌ Modify activities
- ❌ Access other users' data
- ❌ Delete anything

### 🗑️ Revoking Access

**To completely revoke access:**
1. Go to https://www.strava.com/settings/apps
2. Find your app
3. Click "Revoke Access"
4. Delete local tokens: `rm strava_tokens.json`

---

## Troubleshooting

### "Access token expired" errors

**Solution:** The app should auto-refresh. If it doesn't:
```bash
rm strava_tokens.json
python app.py  # Re-authorize
```

### "Invalid refresh token" errors

**Cause:** Refresh token expired or was revoked  
**Solution:** Re-authorize
```bash
rm strava_tokens.json
python app.py
```

### Tokens not saving

**Check:**
1. File permissions in project directory
2. Disk space
3. No errors in console output

---

## Best Practices

✅ **DO:**
- Keep `strava_tokens.json` in `.gitignore`
- Let the app manage token refresh automatically
- Use the "Disconnect" button in web app when done

❌ **DON'T:**
- Share your tokens file
- Commit tokens to git
- Manually edit the tokens file
- Delete tokens unless troubleshooting

---

## Summary

**You only need to authorize ONCE!**

After first authorization:
- CLI: Just run `python app.py` anytime
- Web: Just visit http://localhost:5000 anytime
- Tokens auto-refresh when needed
- No browser popups or clicking required

This is the power of OAuth refresh tokens! 🎉

