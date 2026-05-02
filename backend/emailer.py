import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()


def get_threat_emoji(level: str) -> str:
    return {"Critical": "🔴", "High": "🟠", "Medium": "🟡", "Low": "🟢"}.get(
        level, "⚪"
    )


def get_threat_color(level: str) -> str:
    return {
        "Critical": "#ef4444",
        "High": "#f97316",
        "Medium": "#eab308",
        "Low": "#22c55e",
    }.get(level, "#94a3b8")


def build_email_html(digest: dict) -> str:
    """Build a stunning HTML email digest."""
    date_str = datetime.now().strftime("%B %d, %Y")
    reports = digest.get("reports", [])
    total = len(reports)
    changed = sum(1 for r in reports if r.get("has_changes"))

    # Build each competitor block
    competitor_blocks = ""
    for r in reports:
        changes_html = ""
        if r.get("has_changes") and r.get("changes_found"):
            items = "".join(
                f'<li style="margin:4px 0;color:#fcd34d;font-size:13px;">{c}</li>'
                for c in r["changes_found"]
            )
            changes_html = f"""
            <div style="background:#1a1200;border:1px solid rgba(245,158,11,0.25);
                        border-radius:8px;padding:12px 14px;margin:12px 0;">
              <p style="color:#fbbf24;font-size:11px;font-weight:600;
                        text-transform:uppercase;letter-spacing:.08em;margin:0 0 6px;">
                Changes detected
              </p>
              <ul style="margin:0;padding-left:16px;">{items}</ul>
            </div>"""

        opportunities_html = "".join(
            f'<li style="margin:4px 0;color:#86efac;font-size:13px;">{o}</li>'
            for o in r.get("opportunities", [])[:2]
        )

        tc = get_threat_color(r.get("threat_level", ""))
        te = get_threat_emoji(r.get("threat_level", ""))

        competitor_blocks += f"""
        <div style="background:#1e293b;border-radius:12px;border:1px solid #334155;
                    padding:20px;margin-bottom:16px;">
          <div style="display:flex;justify-content:space-between;
                      align-items:flex-start;margin-bottom:12px;">
            <div>
              <h3 style="color:#fff;font-size:18px;font-weight:700;margin:0 0 4px;">
                {te} {r.get('name', 'Unknown')}
              </h3>
              <p style="color:#94a3b8;font-size:13px;margin:0;">
                {r.get('url', '')}
              </p>
            </div>
            <div style="text-align:right;flex-shrink:0;margin-left:16px;">
              <p style="font-size:28px;font-weight:700;color:{tc};margin:0;line-height:1;">
                {r.get('threat_score', 0)}
              </p>
              <p style="font-size:11px;color:{tc};margin:2px 0 0;">
                {r.get('threat_level', '')} threat
              </p>
            </div>
          </div>

          <p style="color:#cbd5e1;font-size:13px;line-height:1.6;margin:0 0 12px;">
            {r.get('summary', '')}
          </p>

          {changes_html}

          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:12px;">
            <div style="background:#0f172a;border-radius:8px;padding:12px;">
              <p style="color:#64748b;font-size:11px;font-weight:600;
                        text-transform:uppercase;letter-spacing:.08em;margin:0 0 6px;">
                Killer argument
              </p>
              <p style="color:#a5b4fc;font-size:12px;line-height:1.5;margin:0;
                        font-style:italic;">
                "{r.get('killer_argument', '')}"
              </p>
            </div>
            <div style="background:#0f172a;border-radius:8px;padding:12px;">
              <p style="color:#64748b;font-size:11px;font-weight:600;
                        text-transform:uppercase;letter-spacing:.08em;margin:0 0 6px;">
                Your opportunities
              </p>
              <ul style="margin:0;padding-left:16px;">{opportunities_html}</ul>
            </div>
          </div>
        </div>"""

    html = f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0"></head>
<body style="margin:0;padding:0;background:#0a0a0f;font-family:'Segoe UI',Arial,sans-serif;">
  <div style="max-width:640px;margin:0 auto;padding:24px 16px;">

    <!-- Header -->
    <div style="text-align:center;margin-bottom:28px;">
      <div style="display:inline-block;padding:6px 14px;border-radius:999px;
                  background:rgba(99,102,241,.12);border:1px solid rgba(99,102,241,.25);
                  margin-bottom:16px;">
        <span style="color:#818cf8;font-size:12px;font-weight:600;">
          WEEKLY INTELLIGENCE DIGEST
        </span>
      </div>
      <h1 style="color:#fff;font-size:28px;font-weight:700;margin:0 0 8px;">
        Competitor Intel Report
      </h1>
      <p style="color:#64748b;font-size:14px;margin:0;">{date_str}</p>
    </div>

    <!-- Summary bar -->
    <div style="background:#1e293b;border-radius:12px;border:1px solid #334155;
                padding:16px 20px;margin-bottom:20px;
                display:flex;justify-content:space-between;">
      <div style="text-align:center;flex:1;">
        <p style="font-size:24px;font-weight:700;color:#fff;margin:0;">{total}</p>
        <p style="font-size:11px;color:#64748b;margin:4px 0 0;">Competitors tracked</p>
      </div>
      <div style="width:1px;background:#334155;margin:0 16px;"></div>
      <div style="text-align:center;flex:1;">
        <p style="font-size:24px;font-weight:700;
                  color:{'#fbbf24' if changed > 0 else '#4ade80'};margin:0;">
          {changed}
        </p>
        <p style="font-size:11px;color:#64748b;margin:4px 0 0;">With changes</p>
      </div>
      <div style="width:1px;background:#334155;margin:0 16px;"></div>
      <div style="text-align:center;flex:1;">
        <p style="font-size:24px;font-weight:700;color:#818cf8;margin:0;">
          {max((r.get('threat_score',0) for r in reports), default=0)}
        </p>
        <p style="font-size:11px;color:#64748b;margin:4px 0 0;">Highest threat</p>
      </div>
    </div>

    <!-- Competitor blocks -->
    {competitor_blocks}

    <!-- Footer -->
    <div style="text-align:center;padding:20px 0;border-top:1px solid #1e293b;
                margin-top:8px;">
      <p style="color:#334155;font-size:12px;margin:0;">
        Competitor Intel Agent · Automated Weekly Digest
      </p>
      <p style="color:#1e293b;font-size:11px;margin:4px 0 0;">
        Built with AI · Powered by Groq llama-3.3-70b
      </p>
    </div>
  </div>
</body>
</html>"""
    return html


def send_digest_email(
    digest: dict,
    to_email: str,
    from_email: str,
    app_password: str,
) -> dict:
    """
    Send the weekly digest email via Gmail SMTP.
    Uses App Password — no OAuth needed.
    """
    try:
        html_content = build_email_html(digest)
        date_str = datetime.now().strftime("%B %d, %Y")
        total = len(digest.get("reports", []))
        changed = sum(1 for r in digest.get("reports", []) if r.get("has_changes"))

        subject = f"🔍 Weekly Competitor Intel — {total} tracked, {changed} changed — {date_str}"

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"Competitor Intel Agent <{from_email}>"
        msg["To"] = to_email

        msg.attach(MIMEText(html_content, "html"))

        context = ssl.create_default_context()
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as server:
            server.login(from_email, app_password)
            server.sendmail(from_email, to_email, msg.as_string())

        print(f"  ✅ Email sent to {to_email}")
        return {"success": True, "sent_to": to_email}

    except smtplib.SMTPAuthenticationError:
        return {
            "success": False,
            "error": "Gmail authentication failed — check App Password",
        }
    except smtplib.SMTPException as e:
        return {"success": False, "error": f"SMTP error: {str(e)}"}
    except Exception as e:
        return {"success": False, "error": str(e)}
