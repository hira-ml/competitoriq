import asyncio
import sys
import re
from urllib.parse import urljoin, urlparse

# Windows fix — prevents "Event loop is closed" error
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def _scrape_async(url: str) -> dict:
    """Core async browser scraper."""
    try:
        from playwright.async_api import async_playwright
        from bs4 import BeautifulSoup
    except ImportError:
        return {
            "success": False,
            "url": url,
            "error": "Playwright not installed. Run: pip install playwright && playwright install chromium",
        }

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=[
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-web-security",
            ],
        )
        context = await browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            viewport={"width": 1280, "height": 800},
        )
        page = await context.new_page()

        try:
            await page.goto(url, wait_until="networkidle", timeout=25000)
            await page.wait_for_timeout(2500)

            html = await page.content()

            from bs4 import BeautifulSoup

            soup = BeautifulSoup(html, "lxml")

            for tag in soup(
                ["script", "style", "noscript", "svg", "iframe", "nav", "footer"]
            ):
                tag.decompose()

            title = soup.find("title")
            title_txt = title.get_text(strip=True) if title else ""

            meta = soup.find("meta", attrs={"name": "description"})
            meta_desc = meta.get("content", "") if meta else ""

            h1s = [h.get_text(strip=True) for h in soup.find_all("h1")][:5]
            h2s = [h.get_text(strip=True) for h in soup.find_all("h2")][:12]
            h3s = [h.get_text(strip=True) for h in soup.find_all("h3")][:12]

            paras = [
                p.get_text(strip=True)
                for p in soup.find_all("p")
                if len(p.get_text(strip=True)) > 40
            ][:30]

            buttons = [
                b.get_text(strip=True)
                for b in soup.find_all(["button", "a"])
                if 3 < len(b.get_text(strip=True)) < 50
            ]
            cta_kw = [
                "start",
                "try",
                "get",
                "sign",
                "free",
                "demo",
                "buy",
                "join",
                "book",
                "request",
                "learn",
                "contact",
            ]
            ctas = [b for b in buttons if any(k in b.lower() for k in cta_kw)][:10]

            full_text = " ".join(soup.get_text().split())

            # Pricing signal extraction
            pricing_signals = []
            price_patterns = [
                r"\$\d+[\.,]?\d*\s*(\/\s*(mo|month|yr|year|user))?",
                r"free\s*(plan|tier|forever|trial)",
                r"(enterprise|custom)\s*pricing",
                r"(per\s*(seat|user|month|year))",
            ]
            for pattern in price_patterns:
                matches = re.findall(pattern, full_text.lower())
                if matches:
                    pricing_signals.extend([str(m) for m in matches[:3]])

            # Internal links
            base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
            links = []
            for a in soup.find_all("a", href=True):
                full = urljoin(base, a["href"])
                if urlparse(full).netloc == urlparse(url).netloc:
                    links.append(full)
            links = list(set(links))

            imp_kw = [
                "pricing",
                "price",
                "plan",
                "feature",
                "about",
                "product",
                "solution",
                "customer",
            ]
            important_links = [l for l in links if any(k in l.lower() for k in imp_kw)][
                :6
            ]

            await browser.close()
            return {
                "success": True,
                "url": url,
                "method": "browser",
                "title": title_txt,
                "meta_description": meta_desc,
                "h1s": h1s,
                "h2s": h2s,
                "h3s": h3s,
                "paragraphs": paras,
                "ctas": ctas,
                "pricing_signals": pricing_signals,
                "important_links": important_links,
                "full_text": full_text[:6000],
                "word_count": len(full_text.split()),
                "social_links": {},
                "emails": [],
            }

        except Exception as e:
            await browser.close()
            return {"success": False, "url": url, "method": "browser", "error": str(e)}


def scrape_with_browser_sync(url: str) -> dict:
    """
    Sync wrapper — safe to call from anywhere.
    Handles Windows event loop quirks.
    """
    try:
        # Try getting existing loop
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # We're inside an async context — create new loop in thread
            import concurrent.futures

            with concurrent.futures.ThreadPoolExecutor() as pool:
                future = pool.submit(asyncio.run, _scrape_async(url))
                return future.result(timeout=40)
        else:
            return loop.run_until_complete(_scrape_async(url))
    except RuntimeError:
        # No event loop — create fresh one
        return asyncio.run(_scrape_async(url))
    except Exception as e:
        return {"success": False, "url": url, "method": "browser", "error": str(e)}
