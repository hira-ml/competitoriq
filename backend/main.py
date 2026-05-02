from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from contextlib import asynccontextmanager
from agent import run_agent
from memory import list_tracked_competitors, load_last_report
from report import generate_pdf
from scheduler import (
    start_scheduler,
    stop_scheduler,
    run_weekly_monitor,
    get_last_run,
    get_scheduler_status,
)
import io, uvicorn


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start scheduler when server starts
    start_scheduler(interval_hours=168)
    yield
    # Stop scheduler when server shuts down
    stop_scheduler()


app = FastAPI(
    title="Competitor Intelligence Agent API",
    version="3.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    competitor_url: str
    your_company: str
    your_product: str


@app.get("/")
def root():
    return {"status": "live", "message": "CompetitorIQ API 🔥", "version": "3.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    if not req.competitor_url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=400, detail="URL must start with http:// or https://"
        )
    result = run_agent(
        competitor_url=req.competitor_url,
        your_company=req.your_company,
        your_product=req.your_product,
    )
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error"))
    return result


@app.post("/generate-pdf")
def generate_report_pdf(report: dict):
    try:
        pdf_bytes = generate_pdf(report)
        name = report.get("analysis", {}).get("competitor_name", "competitor")
        filename = f"{name.lower().replace(' ', '_')}_intel_report.pdf"
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")


@app.get("/competitors")
def get_tracked():
    return {"competitors": list_tracked_competitors()}


@app.get("/competitors/last-report")
def get_last_report(url: str):
    report = load_last_report(url)
    if not report:
        raise HTTPException(status_code=404, detail="No report found")
    return report


# ── Monitoring endpoints ──────────────────────────────────────────────────


@app.get("/monitor/status")
def monitor_status():
    """Get scheduler status and last run result."""
    return {
        "scheduler": get_scheduler_status(),
        "last_run": get_last_run(),
    }


@app.post("/monitor/run-now")
def monitor_run_now():
    """Trigger the monitor immediately — great for testing."""
    import threading

    thread = threading.Thread(target=run_weekly_monitor, daemon=True)
    thread.start()
    return {"message": "Monitor triggered — check /monitor/status for results"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
