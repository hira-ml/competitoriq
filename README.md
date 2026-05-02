# CompetitorIQ 🔍
### AI-Powered Competitor Intelligence Agent

> Drop a competitor URL. Get a full intelligence report — features, weaknesses, battle card, and recommended actions — in under 60 seconds.

![CompetitorIQ Demo](https://img.shields.io/badge/Status-Live-brightgreen?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![Next.js](https://img.shields.io/badge/Next.js-16-black?style=flat-square&logo=next.js)
![Groq](https://img.shields.io/badge/AI-Groq%20llama--3.3--70b-orange?style=flat-square)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-teal?style=flat-square&logo=fastapi)

---

##  Live Demo

| Service | URL |
|---|---|
| 🌐 Frontend | `https://competitoriq.vercel.app` |
| 🔧 API | `https://competitoriq-backend.onrender.com` |
| 📄 API Docs | `https://competitoriq-backend.onrender.com/docs` |

---

##  What Is This?

**CompetitorIQ** is a full-stack AI agent that automatically:

1. **Scrapes** any competitor website — homepage, pricing page, features page (up to 5 pages)
2. **Analyzes** it using Groq's llama-3.3-70b with a strict evidence-based prompt
3. **Validates** every claimed feature against the scraped content to prevent hallucination
4. **Generates** a structured intelligence report with threat score, battle card, and actions
5. **Tracks** competitors over time and detects changes automatically
6. **Emails** a weekly digest when competitors update their site
7. **Exports** a beautiful PDF report with one click

This is not a wrapper around ChatGPT. It is a multi-step agentic pipeline with memory, change detection, confidence scoring, and output validation.

---

##  Features

###  Intelligent Agent Pipeline
- **Smart scraper** — tries fast HTTP first, falls back to Playwright browser renderer for JS-heavy sites
- **Deep crawler** — scores and visits up to 5 high-value sub-pages (pricing, features, about)
- **Retry engine** — exponential backoff on network failures, never crashes
- **Agent memory** — remembers every past report per competitor

###  Analysis Engine
- **Evidence-based AI** — temperature=0.1, strict instructions, cites sources
- **Threat score formula** — calculated from 7 weighted factors, not a random guess
- **Output validator** — cross-checks every claimed feature against scraped text
- **Reliability badge** — tells you how trustworthy each report is (High/Medium/Low)
- **Change detection** — diffs current vs previous report, flags what shifted

###  Production UI
- Dark-themed Next.js frontend with particle background
- Animated circular threat meter (counts up live)
- 3-tab report — Overview, Battle Card, Actions
- Competitor comparison view (up to 3 side by side)
- Skeleton loader, toast notifications, keyboard shortcuts
- Weekly monitor panel with one-click manual trigger

###  Export
- One-click PDF generation via ReportLab
- Beautiful dark-themed PDF — looks like a $500 consulting report
- Copy report to clipboard as plain text
- Auto-named files: `notion_intel_report.pdf`

###  Weekly Monitoring
- APScheduler runs every 7 days automatically
- Re-analyzes all tracked competitors
- Sends HTML email digest via Gmail SMTP
- Change detection highlights what shifted since last scan

---

##  Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Frontend                          │
│              Next.js 16 + Tailwind                   │
│         Vercel · localhost:3000                      │
└─────────────────┬───────────────────────────────────┘
                  │ HTTP / REST
┌─────────────────▼───────────────────────────────────┐
│                   Backend API                        │
│              FastAPI + Uvicorn                       │
│         Render · localhost:8000                      │
│                                                      │
│  ┌─────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ Scraper │  │  Crawler │  │ Browser Scraper  │   │
│  │  HTTP   │  │  Smart   │  │   Playwright     │   │
│  └────┬────┘  └────┬─────┘  └────────┬─────────┘   │
│       └────────────┴──────────────────┘             │
│                    │                                 │
│  ┌─────────────────▼──────────────────────────────┐ │
│  │              Agent Pipeline                    │ │
│  │  Memory → Scrape → Crawl → AI → Validate      │ │
│  │  → Confidence → Diff → Save                   │ │
│  └─────────────────┬──────────────────────────────┘ │
│                    │                                 │
│  ┌─────────────────▼───────────┐  ┌──────────────┐ │
│  │        Groq AI              │  │  Scheduler   │ │
│  │   llama-3.3-70b-versatile   │  │ APScheduler  │ │
│  └─────────────────────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────┘
                  │
┌─────────────────▼───────────────────────────────────┐
│              Agent Memory                            │
│         JSON files · agent_memory/                   │
│   Per-competitor history · change detection          │
└─────────────────────────────────────────────────────┘
```

---

##  Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16, TypeScript, Tailwind CSS |
| Backend | Python 3.11, FastAPI, Uvicorn |
| AI Model | Groq — llama-3.3-70b-versatile |
| Scraping | Requests, BeautifulSoup4, Playwright |
| PDF Generation | ReportLab |
| Scheduling | APScheduler |
| Email | Gmail SMTP (smtplib) |
| Deployment | Vercel (frontend) + Render (backend) |

---

##  Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- Groq API key (free at console.groq.com)

### 1. Clone the repo
```bash
git clone https://github.com/YOURUSERNAME/competitoriq.git
cd competitoriq
```

### 2. Backend setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
playwright install chromium
```

### 3. Configure environment
```bash
cp .env.example .env
# Open .env and add your keys
```

```env
GROQ_API_KEY=your_groq_api_key_here
YOUR_COMPANY=MyStartup
YOUR_PRODUCT=Your product description
NOTIFY_EMAIL=your@email.com
GMAIL_ADDRESS=your@gmail.com
GMAIL_APP_PASSWORD=your_app_password
```

### 4. Run the backend
```bash
uvicorn main:app --reload --port 8000
```

API is live at `http://localhost:8000`
Interactive docs at `http://localhost:8000/docs`

### 5. Frontend setup
```bash
cd ../frontend
npm install
```

Create `frontend/.env.local`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### 6. Run the frontend
```bash
npm run dev
```

Open `http://localhost:3000` 🎉

---

## 📡 API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Health check |
| `GET` | `/health` | Service status |
| `POST` | `/analyze` | Run full agent pipeline |
| `POST` | `/generate-pdf` | Generate PDF report |
| `GET` | `/competitors` | List all tracked competitors |
| `GET` | `/competitors/last-report` | Get last report for a URL |
| `GET` | `/monitor/status` | Scheduler status + last run |
| `POST` | `/monitor/run-now` | Trigger monitor immediately |

### Example Request
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "competitor_url": "https://notion.so",
    "your_company": "MyStartup",
    "your_product": "Productivity tool for remote teams"
  }'
```

### Example Response
```json
{
  "success": true,
  "competitor_url": "https://notion.so",
  "pages_analyzed": 5,
  "analysis": {
    "competitor_name": "Notion",
    "threat_score": 85,
    "overall_threat_level": "High",
    "tagline": "The AI workspace that works for you",
    "core_features": ["..."],
    "critical_weaknesses": ["..."],
    "battle_card": {
      "your_killer_argument": "..."
    }
  },
  "confidence": {
    "confidence_score": 90,
    "confidence_level": "High"
  },
  "validation": {
    "reliability_level": "High",
    "features_verified": 5
  }
}
```

---

##  Project Structure

```
competitoriq/
├── backend/
│   ├── main.py              # FastAPI server + all endpoints
│   ├── agent.py             # Main agent pipeline (8 steps)
│   ├── scraper.py           # HTTP scraper + smart fallback
│   ├── browser_scraper.py   # Playwright browser renderer
│   ├── crawler.py           # Smart multi-page crawler
│   ├── memory.py            # Agent memory + change detection
│   ├── retry.py             # Retry engine with backoff
│   ├── confidence.py        # Confidence scoring
│   ├── validator.py         # Output validation layer
│   ├── report.py            # PDF generation (ReportLab)
│   ├── scheduler.py         # Weekly monitoring agent
│   ├── emailer.py           # HTML email digest
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx                    # Main page
│   │   ├── layout.tsx
│   │   ├── globals.css
│   │   ├── components/
│   │   │   ├── ReportCard.tsx          # Full report UI
│   │   │   ├── ThreatMeter.tsx         # Animated gauge
│   │   │   ├── ProgressFeed.tsx        # Live agent feed
│   │   │   ├── SkeletonLoader.tsx      # Loading state
│   │   │   ├── Toast.tsx               # Notifications
│   │   │   ├── TrackedSidebar.tsx      # Tracked competitors
│   │   │   ├── MonitorPanel.tsx        # Weekly monitor UI
│   │   │   ├── CompareView.tsx         # Side-by-side compare
│   │   │   ├── ParticleBackground.tsx  # Animated background
│   │   │   └── ShortcutsModal.tsx      # Keyboard shortcuts
│   │   └── lib/
│   │       ├── api.ts                  # API client
│   │       ├── export.ts               # Copy/export utils
│   │       └── useKeyboard.ts          # Keyboard shortcuts hook
│   └── .env.example
│
└── README.md
```

---

##  Deployment

### Backend — Render (Free)
1. Connect your GitHub repo on render.com
2. Set root directory to `backend`
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add all environment variables from `.env.example`

### Frontend — Vercel (Free)
1. Import repo on vercel.com
2. Set root directory to `frontend`
3. Add `NEXT_PUBLIC_API_URL` pointing to your Render URL
4. Deploy

---

##  Keyboard Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl + K` | Focus URL input |
| `Ctrl + D` | Download PDF |
| `Enter` | Run analysis |
| `?` | Show shortcuts modal |
| `Escape` | Close modals |

---

##  How The Agent Pipeline Works

```
1. Memory Check    → Load previous reports for change detection
2. Homepage Scrape → Fast HTTP scraper (falls back to Playwright)
3. Deep Crawl      → Score + visit top 4 sub-pages intelligently
4. Context Build   → Combine all scraped data into AI prompt
5. AI Analysis     → Groq llama-3.3-70b with evidence-based prompt
5b. Validation     → Cross-check every feature vs scraped content
6. Confidence      → Score data richness (0-100)
7. Change Detect   → Diff vs last report, flag what shifted
8. Memory Save     → Store for future comparisons
```

---

##  Built By

**[Hira Shehzad]** — BS Artificial Intelligence, 

Built as a portfolio project to demonstrate full-stack AI engineering:
agentic pipelines, web scraping, LLM integration, REST APIs, and production UI.




---



---

*Built with  using Python, Next.js, and Groq AI*
