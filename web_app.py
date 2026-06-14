"""
FastAPI web server — REST API + static frontend for the Email Classification Agent.
Run with: python web_app.py
Then open: http://127.0.0.1:8000
"""

import logging
import os
from typing import Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response, RedirectResponse
from pydantic import BaseModel, Field

from agent_service import get_job, get_last_records, load_env, start_background_job
from file_export import save_results
from gmail_connector import GmailConnector
from web_helpers import (
    filter_records,
    get_chart_data,
    get_daily_report,
    get_priority_inbox,
    get_stats,
    list_categories_for_api,
    serialize_records,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(BASE_DIR)  # Always run from project folder so paths work

load_dotenv(os.path.join(BASE_DIR, ".env"))
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler(os.path.join(BASE_DIR, "agent.log"), encoding="utf-8")],
)

app = FastAPI(title="Email Classification Agent", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
CSS_FILE = os.path.join(FRONTEND_DIR, "css", "style.css")
JS_FILE = os.path.join(FRONTEND_DIR, "js", "app.js")
INDEX_FILE = os.path.join(FRONTEND_DIR, "index.html")


class ClassifyRequest(BaseModel):
    """Settings sent from the web UI when user clicks Run."""

    max_emails: int = Field(default=1000, ge=1, le=1000)
    days: Optional[int] = Field(default=30, description="7, 30, or null for all time")
    use_ai: bool = True
    auto_label: bool = False


@app.get("/api/health")
def api_health():
    """Simple check that backend is running."""

    return {"status": "ok", "message": "Backend is running"}


@app.get("/api/status")
def api_status():
    """Check if Gmail credentials, token, and Gemini key are configured."""

    env = load_env()
    creds_ok = os.path.exists(env["GMAIL_CREDENTIALS_PATH"])
    token_ok = os.path.exists(env["GMAIL_TOKEN_PATH"])
    gemini_ok = bool(env.get("GEMINI_API_KEY") and env["GEMINI_API_KEY"] != "your_gemini_api_key_here")

    return {
        "gmail_credentials": creds_ok,
        "gmail_token": token_ok,
        "gemini_key": gemini_ok,
        "gmail_connected": token_ok,
        "ready": creds_ok and token_ok,
        "credentials_file": os.path.basename(env["GMAIL_CREDENTIALS_PATH"]),
        "token_file": os.path.basename(env["GMAIL_TOKEN_PATH"]),
    }


@app.post("/api/gmail/connect")
def api_gmail_connect():
    """
    Connect Gmail via OAuth — opens browser for Google login.
    Creates token.json on success.
    """

    env = load_env()
    if not os.path.exists(env["GMAIL_CREDENTIALS_PATH"]):
        raise HTTPException(
            status_code=400,
            detail=(
                "credentials.json not found. Place it in the email_agent folder: "
                f"{env['GMAIL_CREDENTIALS_PATH']}"
            ),
        )

    try:
        gmail = GmailConnector(
            credentials_path=env["GMAIL_CREDENTIALS_PATH"],
            token_path=env["GMAIL_TOKEN_PATH"],
            allow_modify=False,
        )
        if gmail.connect():
            return {
                "connected": True,
                "message": "Gmail connected successfully! You can now classify emails.",
            }
        raise HTTPException(
            status_code=500,
            detail="Gmail connection failed. Check credentials.json and Google Cloud setup.",
        )
    except HTTPException:
        raise
    except Exception:
        logging.exception("Gmail connect error")
        raise HTTPException(
            status_code=500,
            detail="Gmail login failed. A browser window should open — allow Gmail access.",
        )


@app.get("/gmail/callback")
def gmail_oauth_callback(code: str = "", error: str = ""):
    """OAuth callback endpoint for Gmail authentication."""
    
    if error:
        return RedirectResponse(url=f"/?error={error}")
    
    if not code:
        return RedirectResponse(url="/?error=no_code")
    
    try:
        # Redirect back to frontend
        return RedirectResponse(url="/?connected=true")
    except Exception as e:
        logging.exception("OAuth callback error")
        return RedirectResponse(url=f"/?error={str(e)}")


@app.get("/api/categories")
def api_categories():
    """List all email categories for filter dropdowns."""

    return {"categories": list_categories_for_api()}


@app.post("/api/classify")
def api_classify(body: ClassifyRequest):
    """Start a background classification job."""

    env = load_env()
    if not os.path.exists(env["GMAIL_CREDENTIALS_PATH"]):
        raise HTTPException(status_code=400, detail="credentials.json missing in email_agent folder.")

    if not os.path.exists(env["GMAIL_TOKEN_PATH"]):
        raise HTTPException(
            status_code=400,
            detail="Gmail not connected yet. Click 'Connect Gmail' first.",
        )

    job_id = start_background_job(
        max_emails=body.max_emails,
        days=body.days,
        use_ai=body.use_ai and bool(env.get("GEMINI_API_KEY")),
        auto_label=body.auto_label,
        env=env,
    )
    return {"job_id": job_id}


@app.get("/api/jobs/{job_id}")
def api_job_status(job_id: str):
    """Poll job progress and get results when finished."""

    job = get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    payload = {
        "job_id": job.job_id,
        "status": job.status,
        "phase": job.phase,
        "progress": job.progress,
        "total": job.total,
        "message": job.message,
        "error": job.error,
    }

    if job.status == "done":
        payload["records"] = serialize_records(job.records)
        payload["stats"] = get_stats(job.records)

    return payload


@app.get("/api/results")
def api_results(category: str = "", urgent_only: bool = False):
    """Get last classified emails with optional filters."""

    records = get_last_records()
    if not records:
        return {"records": [], "stats": get_stats([])}

    filtered = filter_records(records, category=category, urgent_only=urgent_only)
    return {"records": filtered, "stats": get_stats(records)}


@app.get("/api/stats/chart")
def api_chart():
    """Bar chart data for stats dashboard."""

    return {"chart": get_chart_data(get_last_records())}


@app.get("/api/priority")
def api_priority():
    """Top 5 urgent emails."""

    return {"priority": get_priority_inbox(get_last_records())}


@app.get("/api/daily-report")
def api_daily_report():
    """Today's email breakdown."""

    return get_daily_report(get_last_records())


@app.post("/api/save")
def api_save():
    """Export results to output/classified_emails.json and .csv."""

    records = get_last_records()
    if not records:
        raise HTTPException(status_code=400, detail="No results to save. Run classification first.")

    ok = save_results(records)
    if not ok:
        raise HTTPException(status_code=500, detail="Could not save files.")

    return {"saved": True, "json": "output/classified_emails.json", "csv": "output/classified_emails.csv"}


# --- Frontend pages (explicit routes so CSS/JS always load) ---

@app.get("/")
def serve_index():
    """Main dashboard page."""

    return FileResponse(INDEX_FILE, media_type="text/html")


@app.get("/css/style.css")
def serve_css():
    """Stylesheet — served directly (no broken static mount)."""

    return FileResponse(CSS_FILE, media_type="text/css")


@app.get("/js/app.js")
def serve_js():
    """Frontend JavaScript."""

    return FileResponse(JS_FILE, media_type="application/javascript")


@app.get("/favicon.ico")
def favicon():
    """Empty favicon to avoid 404 noise."""

    return Response(status_code=204)


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("WEB_PORT", "8000"))
    print("\n" + "=" * 50)
    print("  EMAIL AGENT — Web Dashboard")
    print("=" * 50)
    print(f"\n  Open in browser:  http://127.0.0.1:{port}")
    print("  Do NOT open index.html directly!\n")
    print("=" * 50 + "\n")
    uvicorn.run(app, host="127.0.0.1", port=port, reload=False)
