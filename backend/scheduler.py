import os
import json
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from agent import run_agent
from memory import list_tracked_competitors, load_last_report
from emailer import send_digest_email

load_dotenv()

scheduler = BackgroundScheduler()
_last_run_result: dict = {}
_is_running: bool = False


def build_digest(reports: list) -> dict:
    """Build the digest data structure from a list of reports."""
    digest_reports = []

    for report in reports:
        if not report.get("success"):
            continue

        a = report.get("analysis", {})
        changes = report.get("changes") or {}

        digest_reports.append(
            {
                "name": a.get("competitor_name", "Unknown"),
                "url": report.get("competitor_url", ""),
                "threat_score": a.get("threat_score", 0),
                "threat_level": a.get("overall_threat_level", "Unknown"),
                "summary": a.get("executive_summary", ""),
                "killer_argument": a.get("battle_card", {}).get(
                    "your_killer_argument", ""
                ),
                "opportunities": a.get("opportunities_for_you", []),
                "has_changes": changes.get("has_changes", False),
                "changes_found": changes.get("changes_found", []),
            }
        )

    return {
        "generated_at": datetime.now().isoformat(),
        "total": len(digest_reports),
        "reports": digest_reports,
    }


def run_weekly_monitor():
    """
    The main monitoring job:
    1. Load all tracked competitors from memory
    2. Re-analyze each one
    3. Build digest
    4. Send email
    """
    global _last_run_result, _is_running

    if _is_running:
        print("⚠️  Monitor already running — skipping")
        return

    _is_running = True
    print(f"\n{'='*55}")
    print(f"📡 Weekly Monitor Starting: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*55}")

    try:
        # Get all tracked competitors
        tracked = list_tracked_competitors()

        if not tracked:
            print("  ℹ️  No competitors tracked yet — nothing to monitor")
            _last_run_result = {
                "success": True,
                "message": "No competitors tracked yet",
                "ran_at": datetime.now().isoformat(),
            }
            return

        print(f"  📋 Found {len(tracked)} tracked competitor(s)")

        # Load config from env
        your_company = os.getenv("YOUR_COMPANY", "MyStartup")
        your_product = os.getenv("YOUR_PRODUCT", "Our product")
        to_email = os.getenv("NOTIFY_EMAIL", "")
        from_email = os.getenv("GMAIL_ADDRESS", "")
        app_password = os.getenv("GMAIL_APP_PASSWORD", "")

        # Re-analyze each competitor
        fresh_reports = []
        for comp in tracked:
            url = comp.get("url")
            name = comp.get("competitor_name", url)
            print(f"\n  🔍 Re-analyzing: {name}")
            try:
                report = run_agent(
                    competitor_url=url,
                    your_company=your_company,
                    your_product=your_product,
                )
                fresh_reports.append(report)
                print(
                    f"  ✅ Done: {name} — Score: {report.get('analysis', {}).get('threat_score', 0)}/100"
                )
            except Exception as e:
                print(f"  ❌ Failed: {name} — {e}")

        # Build digest
        digest = build_digest(fresh_reports)
        changed_count = sum(1 for r in digest["reports"] if r.get("has_changes"))

        print(f"\n  📊 Digest built:")
        print(f"     Total analyzed:  {len(fresh_reports)}")
        print(f"     With changes:    {changed_count}")

        # Send email if configured
        if to_email and from_email and app_password:
            print(f"\n  📧 Sending digest to {to_email}...")
            result = send_digest_email(
                digest=digest,
                to_email=to_email,
                from_email=from_email,
                app_password=app_password,
            )
            print(f"  {'✅' if result['success'] else '❌'} Email: {result}")
        else:
            print(
                "  ⚠️  Email not configured — skipping send (set NOTIFY_EMAIL, GMAIL_ADDRESS, GMAIL_APP_PASSWORD in .env)"
            )

        _last_run_result = {
            "success": True,
            "ran_at": datetime.now().isoformat(),
            "analyzed": len(fresh_reports),
            "changed": changed_count,
            "email_sent": bool(to_email and from_email and app_password),
            "digest": digest,
        }

        print(f"\n✅ Monitor complete!")
        print(f"{'='*55}\n")

    except Exception as e:
        print(f"❌ Monitor failed: {e}")
        _last_run_result = {
            "success": False,
            "error": str(e),
            "ran_at": datetime.now().isoformat(),
        }
    finally:
        _is_running = False


def start_scheduler(interval_hours: int = 168):
    """
    Start the background scheduler.
    Default: 168 hours = exactly 1 week.
    """
    if not scheduler.running:
        scheduler.add_job(
            run_weekly_monitor,
            trigger=IntervalTrigger(hours=interval_hours),
            id="weekly_monitor",
            name="Weekly Competitor Monitor",
            replace_existing=True,
        )
        scheduler.start()
        print(
            f"⏰ Scheduler started — runs every {interval_hours}h ({interval_hours//24} days)"
        )


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown()
        print("⏹️  Scheduler stopped")


def get_last_run() -> dict:
    return _last_run_result


def get_scheduler_status() -> dict:
    if not scheduler.running:
        return {"running": False, "jobs": []}

    jobs = []
    for job in scheduler.get_jobs():
        jobs.append(
            {
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time),
            }
        )
    return {"running": True, "jobs": jobs}
