# Gmail & OpenAI Setup Guide (Beginner Friendly)

Follow these steps to connect your real Gmail account to the Email Classification Agent.

---

## What is OAuth2? (Simple Explanation)

**OAuth2** is a safe way for apps to access your Gmail **without** storing your Google password.  
You sign in once in the browser, Google gives the app a **token**, and the app uses that token instead of your password.

---

## Part A — Google Gmail API Setup

### Step 1: Open Google Cloud Console

Go to: [https://console.cloud.google.com](https://console.cloud.google.com)

Sign in with the **same Google account** you use for Gmail.

### Step 2: Create a New Project

1. Click the project dropdown at the top (next to "Google Cloud").
2. Click **New Project**.
3. Name it: **Email Agent**
4. Click **Create** and wait until it finishes.

### Step 3: Enable Gmail API

1. Make sure **Email Agent** is selected as the project.
2. Go to **APIs & Services** → **Library**.
3. Search for **Gmail API**.
4. Click it, then click **Enable**.

### Step 4: Configure OAuth Consent Screen

1. Go to **APIs & Services** → **OAuth consent screen**.
2. Choose **External** (unless you use Google Workspace internally).
3. Fill in:
   - App name: `Email Agent`
   - User support email: your email
   - Developer contact: your email
4. Click **Save and Continue** through Scopes (defaults are OK for testing).
5. Under **Test users**, add your Gmail address.
6. Finish the wizard.

### Step 5: Create OAuth 2.0 Credentials (Desktop App)

1. Go to **APIs & Services** → **Credentials**.
2. Click **+ Create Credentials** → **OAuth client ID**.
3. Application type: **Desktop app**
4. Name: `Email Agent Desktop`
5. Click **Create**, then **Download JSON**.

### Step 6: Put `credentials.json` in the Project Folder

1. Rename the downloaded file to **`credentials.json`** (if needed).
2. Move it into your `email_agent` folder (same folder as `main.py`).
3. In `.env`, set:
   ```
   GMAIL_CREDENTIALS_PATH=credentials.json
   ```

### Step 7: First Run — Browser Login

1. Open a terminal in the `email_agent` folder.
2. Run:
   ```bash
   pip install -r requirements.txt
   python main.py
   ```
3. Your browser opens — choose your Google account.
4. Click **Allow** for Gmail access.
5. A file **`token.json`** is created automatically. You usually **won’t** need to log in again.

---

## Part B — Google Gemini API Key (for AI Classification)

1. Go to [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Sign in with your Google account.
3. Click **Create API key**.
4. Copy the key and paste it in your `.env` file:
   ```
   GEMINI_API_KEY=AIzaSy-your-key-here
   GEMINI_MODEL=gemini-1.5-flash
   ```
5. Never share this key or commit `.env` to GitHub.

If you skip Gemini, the agent still works using **keyword-only** classification.

---

## Part C — Create Your `.env` File

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
   (On Mac/Linux: `cp .env.example .env`)
2. Edit `.env` and add your Gemini API key from Google AI Studio.

---

## Common Errors & Fixes

| Error | What to do |
|--------|------------|
| `credentials.json not found` | Download OAuth JSON from Google Cloud and place it in `email_agent/`. |
| `Access blocked: app not verified` | Add your Gmail as a **Test user** on the OAuth consent screen. |
| `Gmail API has not been used` | Enable **Gmail API** in Google Cloud Library. |
| `invalid_grant` / token errors | Delete `token.json` and run `python main.py` again to re-login. |
| Gemini `403` / invalid API key | Check `GEMINI_API_KEY` in `.env` has no extra spaces. Enable Generative Language API. |
| Gemini rate limit | Wait a minute, use fewer emails, or switch to keyword-only mode. |
| No emails fetched | Try **All time** filter or increase email count; check inbox has messages. |

---

## Auto-Labeling in Gmail (Bonus)

If you choose **Apply Gmail labels** when running the agent:

- The app needs permission to modify Gmail (it will request `gmail.modify` scope).
- Labels appear as `EmailAgent/BUSINESS`, `EmailAgent/PROMOTIONAL`, etc.
- You may need to delete `token.json` and log in again if you previously only used read-only access.

---

## Security Tips

- Do **not** upload `credentials.json`, `token.json`, or `.env` to public websites.
- Add them to `.gitignore` if you use Git.
- Revoke access anytime: [Google Account → Security → Third-party access](https://myaccount.google.com/permissions).

---

You're ready! Run the **terminal app**:

```bash
python main.py
```

Or launch the **web dashboard**:

```bash
pip install -r requirements.txt
python web_app.py
```

Then open **http://127.0.0.1:8000** in your browser.
