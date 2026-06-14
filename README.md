# 📧 Email Classification Agent - Complete Project

## ✨ Features

**AI-Powered Email Organization** using Google Gemini API
- 🤖 **Intelligent Classification** - Uses Gemini AI to categorize emails into 15 categories
- 🌐 **Web Dashboard** - Beautiful web UI with real-time progress tracking
- ⌨️ **CLI Mode** - Full-featured terminal interface
- 🔐 **OAuth2 Secure** - Your Gmail password stays with Google
- 💾 **Smart Caching** - Classify emails once, reuse results
- 📊 **Rich Analytics** - Category stats, priority inbox, daily reports
- 📥 **Gmail Integration** - Auto-label emails in your inbox
- 📤 **Export** - Save results as JSON & CSV
- ⚡ **Free Tier Friendly** - Uses Gemini 1.5-flash (free API)
- 🔄 **Fallback Mode** - Works without API key using keyword matching

---

## 📦 What's Included

```
email_agent/
├── 🎯 Core Engine
│   ├── main.py                 # Terminal UI entry point
│   ├── web_app.py             # FastAPI web server
│   ├── agent_service.py        # Shared pipeline logic
│   ├── classifier.py           # Gemini AI + keyword fallback
│   └── gmail_connector.py      # Gmail OAuth2 & API
│
├── 🛠️ Utilities
│   ├── categories.py           # 15 email categories with keywords
│   ├── display.py              # Terminal formatting & charts
│   ├── file_export.py          # Save to JSON/CSV
│   ├── gmail_parse.py          # Parse Gmail API messages
│   ├── prompts.py              # Interactive CLI prompts
│   ├── web_helpers.py          # Web API helpers
│   └── .env.example            # Environment template
│
├── 🎨 Frontend
│   └── frontend/
│       ├── index.html          # Web dashboard
│       ├── css/style.css       # Styling
│       └── js/app.js           # Client-side logic
│
├── 📄 Configuration
│   ├── credentials.json        # Gmail OAuth credentials
│   ├── .env                    # Environment variables (API keys)
│   ├── requirements.txt        # Python dependencies
│   └── credentials_setup.md    # Gmail setup guide
│
└── 📊 Output
    └── output/                 # Classified results & cache
        ├── classification_cache.json
        ├── classified_emails.json
        └── classified_emails.csv
```

---

## 🚀 Quick Start (5 minutes)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Gemini API Key

Already configured ✅ in `.env`:
```
GEMINI_API_KEY=AIzaSyDpLNk89qYTKMxPOkuYmCNhNW676mPX7RI
```

### 3. Run Web Dashboard

```bash
python web_app.py
```

Then open: **http://127.0.0.1:8000**

### 4. Connect Gmail & Classify

1. Click "🔗 Connect Gmail Account"
2. Login with your Google account
3. Set options: How many emails? Date range? Use AI?
4. Click "Run Classification"
5. Watch real-time progress & view results

---

## 📧 Email Categories (15 Total)

| # | Category | Emoji | Examples |
|---|----------|-------|----------|
| 1 | BUSINESS | 💼 | Meetings, proposals, contracts, invoices |
| 2 | PERSONAL | 👤 | Family, friends, personal messages |
| 3 | SOCIAL | 📱 | Facebook, LinkedIn, Twitter, Instagram |
| 4 | PROMOTIONAL | 🏷️ | Sales, discounts, marketing offers |
| 5 | NOTIFICATIONS | 🔔 | Order confirmations, receipts |
| 6 | NEWSLETTERS | 📰 | News, blogs, subscriptions |
| 7 | SUPPORT | 🆘 | Help tickets, support responses |
| 8 | SECURITY | 🔒 | Password resets, 2FA, verification |
| 9 | FINANCE | 💰 | Bank statements, tax documents |
| 10 | TRAVEL | ✈️ | Flights, hotels, bookings |
| 11 | ENTERTAINMENT | 🎬 | Movies, music, events, tickets |
| 12 | HEALTH | 🏥 | Medical, appointments, pharmacy |
| 13 | SPAM | 🚫 | Phishing, unwanted emails |
| 14 | URGENT | 🔴 | High-priority, requires action |
| 15 | OTHER | ❓ | Doesn't fit above categories |

---

## 🌐 Web UI Features

### Dashboard (Main Page)
- ✅ Setup status panel (Gmail creds, token, API key)
- 🔗 One-click Gmail connection
- ⚙️ Settings: email count, date range, AI mode, auto-label
- ▶️ Start classification
- 📊 Real-time progress bar

### Results View
- 📋 Table with all classified emails
- 🎨 Color-coded by category
- ⭐ Confidence score bars
- 🚩 Urgent indicator
- 📧 Sender, subject, date
- 🏷️ Category breakdown stats

### Filter Views
- 📁 Filter by category dropdown
- 🔴 Show urgent-only
- 📊 Category statistics
- 📈 Confidence distribution chart
- 📅 Daily breakdown by date

### Export
- 💾 Save to JSON file
- 📊 Export to CSV for Excel
- 📋 View raw email data

### Priority Inbox
- 🔴 Top 5 urgent emails
- ⭐ Sorted by confidence score
- 👉 Quick access to action items

### Daily Report
- 📅 Today's email breakdown
- 📊 By category & count
- 🎯 Urgency summary

---

## ⌨️ CLI (Terminal) Mode

### Run Terminal UI

```bash
python main.py
```

### Interactive Prompts

```
📧 EMAIL CLASSIFICATION AGENT 📧
Smart Gemini-powered Gmail organizer

How many emails to fetch? [50]: 30

Filter by date:
  1) Last 7 days
  2) Last 30 days
  3) All time
Choose [2]: 2

Classifier: 1) Gemini AI  2) Keyword-only
Choose [1]: 1

Apply Gmail labels based on classification? (y/N): n

[Connecting to Gmail...]
[Connected] Fetching 30 emails...
[Classifying emails...]

═══════════════════════════════════════════════════
                 Classified Emails
═══════════════════════════════════════════════════
#  Category     Sender            Subject          Conf. Urgent? Date
1  💼 BUSINESS   john@company.com  Meeting Tomorrow 0.95  -      2026-06-01
2  🏷️  PROMO      amazon@...       50% OFF Sale     0.88  -      2026-06-01
3  🔔 NOTIF      order@paypal.com  Order Confirmed  0.92  -      2026-06-01
...

Category breakdown: BUSINESS: 8 emails | PROMOTIONAL: 5 emails | ...

What next?
  1) Save  2) Urgent only  3) Filter category
  4) Priority inbox  5) Daily report  6) Stats chart
  7) Re-run  8) Exit
Choose [8]:
```

---

## ⚙️ Configuration

### `.env` File

```ini
# Gmail API
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json

# Google Gemini
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash

# Settings
MAX_EMAILS=50
DEFAULT_DAYS=30
CACHE_ENABLED=true
WEB_PORT=8000
```

### Environment Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `GMAIL_CREDENTIALS_PATH` | credentials.json | Path to Gmail OAuth2 JSON |
| `GMAIL_TOKEN_PATH` | token.json | Path to OAuth2 token (auto-created) |
| `GEMINI_API_KEY` | (required) | Google Gemini API key |
| `GEMINI_MODEL` | gemini-1.5-flash | Model to use (1.5-pro also free) |
| `MAX_EMAILS` | 50 | Default emails to fetch (1-200) |
| `DEFAULT_DAYS` | 30 | Days to look back (null for all) |
| `CACHE_ENABLED` | true | Cache classifications |
| `WEB_PORT` | 8000 | Web server port |

---

## 🔐 Security & Privacy

✅ **OAuth2**: Password never leaves Google  
✅ **Token Local**: Stored in `token.json` only on your machine  
✅ **No Third Parties**: Data only sent to Gemini API for classification  
✅ **Open Source**: Review code, run locally  
✅ **Easy Logout**: Delete `token.json` to disconnect  

---

## 📚 API Endpoints

### Web API (FastAPI)

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/api/health` | Backend status check |
| GET | `/api/status` | Check setup (creds, token, key) |
| GET | `/api/categories` | List all categories |
| POST | `/api/gmail/connect` | OAuth login flow |
| POST | `/api/classify` | Start background job |
| GET | `/api/jobs/{job_id}` | Poll job progress |
| GET | `/api/results` | Get last results |
| GET | `/api/stats/chart` | Stats for dashboard |
| GET | `/api/priority` | Top 5 urgent emails |
| GET | `/api/daily-report` | Today's breakdown |
| POST | `/api/save` | Export JSON/CSV |

---

## 🛠️ How It Works

### Classification Pipeline

```
1. Gmail Connect
   └─ OAuth2 login → token.json created

2. Fetch Emails
   └─ Query: last N days, max M emails

3. Classify Each Email
   ├─ Check cache (if enabled)
   ├─ Call Gemini API with prompt
   ├─ Parse JSON response
   └─ Fallback to keyword matching if needed

4. Display Results
   ├─ Terminal table or Web UI
   ├─ Category stats
   └─ Save to JSON/CSV (optional)

5. Optional: Auto-Label
   └─ Create/apply Gmail labels
```

### AI Classification

Gemini receives:
- Email subject
- Sender
- Body preview (first 1500 chars)
- Category definitions & keywords

Gemini returns JSON:
```json
{
  "category": "BUSINESS",
  "confidence": 0.95,
  "reason": "Meeting discussion about Q2 budget",
  "is_urgent": false,
  "summary": "Meeting invitation for budget review"
}
```

### Keyword Fallback

If Gemini unavailable:
1. Score each category by keyword matches
2. Pick highest scoring category
3. Return confidence 0.4–0.95

---

## 🐛 Troubleshooting

### "credentials.json not found"
→ Download from Google Cloud Console → Save in project folder

### "Gemini API key invalid"
→ Get free key from [Google AI Studio](https://aistudio.google.com/app/apikey)

### "Gmail connection failed"
→ Delete `token.json` and retry (forces re-login)

### "Web UI shows Backend not running"
→ Run `python web_app.py` in terminal first

### "Port 8000 already in use"
→ Change in `.env`: `WEB_PORT=8001`

### Slow classification
→ Normal first run — Gemini needs to think  
→ Caching helps second run (~instant)

---

## 📊 Output Files

| File | Format | Purpose |
|------|--------|---------|
| `output/classified_emails.json` | JSON | Structured email data |
| `output/classified_emails.csv` | CSV | Excel-ready format |
| `output/classification_cache.json` | JSON | Internal cache |
| `agent.log` | Text | Debug logs |
| `token.json` | JSON | OAuth token (auto-created) |

---

## 🔑 Free API Tier

**Google Gemini**: Free API up to 15 requests/minute
- ✅ `gemini-1.5-flash`: Fast, recommended
- ✅ `gemini-1.5-pro`: More accurate
- ✅ `gemini-2.0-flash`: Newest (experimental)

No credit card needed. 100% free.

---

## 💡 Tips & Tricks

1. **First run slower** - Gemini thinking time  
2. **Enable caching** - Same email never classified twice  
3. **Batch size** - 10 emails per batch to avoid rate limits  
4. **Keyword fallback** - Works perfectly without API key  
5. **Auto-label carefully** - Easily removed from Gmail  
6. **Export often** - Keep backups of results  

---

## 📖 Learn More

- [Gmail Setup Guide](credentials_setup.md)
- [Setup Instructions](SETUP_GUIDE.md)
- [Google AI Studio](https://aistudio.google.com)
- [Google Cloud Console](https://console.cloud.google.com)

---

## 📋 Project Status

✅ **Complete & Working**
- ✅ Gemini AI classification
- ✅ Keyword fallback mode
- ✅ Gmail OAuth2 integration
- ✅ Web dashboard with FastAPI
- ✅ Terminal CLI with Rich UI
- ✅ Caching system
- ✅ Export to JSON/CSV
- ✅ Auto-labeling support
- ✅ 15 email categories
- ✅ Progress tracking
- ✅ Error handling

---

## 🎯 Next Steps

1. Run: `python web_app.py`
2. Open: `http://127.0.0.1:8000`
3. Click: "Connect Gmail"
4. Login: With your Google account
5. Run: Classification with AI
6. Enjoy: Organized inbox! 📧✨

---

**Happy email organizing! 🚀**
