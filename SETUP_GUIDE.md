# Email Classification Agent - Setup & Usage Guide

## 📋 Overview

This is an **AI-powered Email Classification Agent** that:
- ✅ Connects to your Gmail account via OAuth2 (secure, no password stored)
- ✅ Fetches emails from your inbox
- ✅ Classifies emails using **Google Gemini AI** (or keyword fallback)
- ✅ Provides a web UI dashboard to view results
- ✅ Optionally auto-labels emails in Gmail
- ✅ Caches results for fast re-processing

---

## 🚀 Quick Start

### Step 1: Install Python Packages

```bash
pip install -r requirements.txt
```

**Already installed?** All dependencies are installed. Check status:
- ✅ `google-auth` - Gmail OAuth
- ✅ `google-generativeai` - Gemini AI API
- ✅ `fastapi` - Web server
- ✅ `rich` - Beautiful terminal UI
- ✅ `pandas` - Data handling

### Step 2: Set Up Environment Variables

Check your `.env` file:

```
# Gmail API
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json

# Google Gemini (for AI classification)
GEMINI_API_KEY=AIzaSyDpLNk89qYTKMxPOkuYmCNhNW676mPX7RI
GEMINI_MODEL=gemini-1.5-flash

# Settings
MAX_EMAILS=50
DEFAULT_DAYS=30
CACHE_ENABLED=true
WEB_PORT=8000
```

**Important:** Your Gemini API key is already configured ✅

### Step 3: Check Gmail Setup

You have `credentials.json` configured ✅

**If you don't have it yet:**
1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project named "Email Agent"
3. Enable Gmail API
4. Create OAuth 2.0 Desktop credentials
5. Download the JSON file and save as `credentials.json` in this folder
6. Follow [credentials_setup.md](credentials_setup.md) for detailed steps

---

## 🎯 Run the Agent

### Option 1: Web UI (Recommended)

```bash
python web_app.py
```

Then open: **http://127.0.0.1:8000**

**Features:**
- 🔗 Connect Gmail with one click
- 📊 Dashboard with stats and charts
- 📅 Filter by date
- 🤖 Toggle AI vs keyword classification
- 📥 Priority inbox view
- 💾 Export results to CSV

### Option 2: Terminal UI (Advanced)

```bash
python main.py
```

**Interactive prompts:**
- How many emails to fetch? (1-200)
- Filter by: last 7 days, 30 days, or all time
- Use AI classification or keyword-only?
- Auto-label emails in Gmail?

---

## 📧 Email Categories

The agent classifies emails into 15 categories:

| Category | Emoji | Examples |
|----------|-------|----------|
| BUSINESS | 💼 | Meetings, invoices, contracts |
| PERSONAL | 👤 | Family, friends, personal messages |
| SOCIAL | 📱 | Facebook, LinkedIn, Twitter, Instagram |
| PROMOTIONAL | 🏷️ | Sales, discounts, marketing |
| NOTIFICATIONS | 🔔 | Order confirmations, receipts |
| NEWSLETTERS | 📰 | Blogs, news, subscriptions |
| SUPPORT | 🆘 | Help tickets, support responses |
| SECURITY | 🔒 | Password resets, 2FA, verification |
| FINANCE | 💰 | Bank statements, tax documents |
| TRAVEL | ✈️ | Flights, hotels, bookings |
| ENTERTAINMENT | 🎬 | Movies, music, events, tickets |
| HEALTH | 🏥 | Medical, appointments, pharmacy |
| SPAM | 🚫 | Phishing, unwanted emails |
| URGENT | 🔴 | High-priority, requires action |
| OTHER | ❓ | Doesn't fit above |

---

## 🔧 Configuration

### Gemini Model Options

Available free-tier models:
- `gemini-1.5-flash` (recommended) - Fast, free tier ✅
- `gemini-1.5-pro` - More accurate, limited free calls
- `gemini-2.0-flash` - Newest model

To change:
```
GEMINI_MODEL=gemini-2.0-flash
```

### Cache Settings

Enable cache to skip re-classifying emails:
```
CACHE_ENABLED=true
```

Cache file: `output/classification_cache.json`

### Max Emails & Date Filter

```
MAX_EMAILS=50          # 1-200 emails per run
DEFAULT_DAYS=30        # Days to look back (null for all time)
```

---

## 🐛 Troubleshooting

### Problem: "credentials.json not found"

**Solution:**
1. Download your Gmail OAuth2 credentials from [Google Cloud Console](https://console.cloud.google.com)
2. Save as `credentials.json` in this folder
3. Run the agent and login when browser opens

### Problem: Gemini API key not working

**Solution:**
1. Get free API key: [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Add to `.env`:
   ```
   GEMINI_API_KEY=your_key_here
   ```
3. Restart the agent

### Problem: Gmail connection fails

**Solution:**
- Make sure Gmail API is enabled in Google Cloud Console
- Delete `token.json` to force re-authentication
- Check that credentials.json is valid JSON

### Problem: Web UI shows "Backend not running"

**Solution:**
```bash
python web_app.py
```

Check:
- Is port 8000 in use? Change: `WEB_PORT=8001` in `.env`
- Any errors in console? Post the error message

---

## 📊 Output Files

| File | Purpose |
|------|---------|
| `output/classification_cache.json` | Cached classifications |
| `output/classified_emails_*.csv` | Exported email results |
| `agent.log` | Debug logs |
| `token.json` | Gmail OAuth token (auto-generated) |

---

## 🎨 Keyboard Shortcuts (Terminal UI)

- `q` - Quit
- `f` - Filter by category
- `u` - Show urgent emails only
- `s` - Show statistics dashboard
- `p` - Show priority inbox
- `e` - Export to CSV

---

## 📝 Examples

### Fetch 30 emails from last 7 days with AI

```bash
python main.py
```
Then select:
- Max emails: 30
- Date filter: 7 days
- Use AI: Yes
- Auto-label: No

### Web UI - Classify all emails and auto-label

1. Open http://127.0.0.1:8000
2. Click "Connect Gmail"
3. Set: 100 emails, 30 days, AI enabled, Auto-label ON
4. Click "Run Classification"
5. Watch the real-time progress dashboard
6. View results and stats

### Keyword-only classification (no API key needed)

```env
GEMINI_API_KEY=
```

The agent will fall back to keyword matching using category-specific terms.

---

## 🔐 Privacy & Security

- ✅ OAuth2: Your password never leaves Google
- ✅ Token stored locally: `token.json` (delete to logout)
- ✅ No data sent to third parties (except Gemini API for classification)
- ✅ Open source: Review code, run locally

---

## 📚 API Endpoints (Web)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/health` | GET | Check backend status |
| `/api/status` | GET | Check setup (credentials, token, API key) |
| `/api/categories` | GET | List all categories |
| `/api/gmail/connect` | POST | Open Gmail OAuth login |
| `/api/classify` | POST | Start classification job |
| `/api/job/{job_id}` | GET | Check job progress |
| `/api/last-records` | GET | Get last results |
| `/api/export` | GET | Export to CSV |

---

## 💡 Tips

1. **First run takes longer** - Gemini needs to think about each email
2. **Cache helps a lot** - Same email classified only once
3. **Batch processing** - Agent processes 10 emails at a time to avoid rate limits
4. **Auto-label carefully** - Labels applied permanently to Gmail (easily removed)
5. **Keep API key safe** - Don't commit `.env` to git

---

## 📦 Dependencies

See [requirements.txt](requirements.txt) for full list:
- `google-auth` - Gmail authentication
- `google-api-python-client` - Gmail API
- `google-generativeai` - Gemini AI
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `rich` - Terminal UI
- `pandas` - Data processing
- `python-dotenv` - Environment variables

---

## ❓ Need Help?

1. Check `agent.log` for detailed error messages
2. Review [credentials_setup.md](credentials_setup.md) for Gmail setup
3. Test with smaller email counts first (e.g., 10 emails)
4. Verify `.env` file has all required variables

---

**Happy email organizing! 📧✨**
