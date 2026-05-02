import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
}


def clean_text(text: str) -> str:
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line]
    return " ".join(lines)


def extract_emails(text: str) -> list:
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    return list(set(re.findall(pattern, text)))


def extract_social_links(soup) -> dict:
    socials = {}
    platforms = {
        "twitter": ["twitter.com", "x.com"],
        "linkedin": ["linkedin.com"],
        "facebook": ["facebook.com"],
        "instagram": ["instagram.com"],
        "youtube": ["youtube.com"],
        "github": ["github.com"],
    }
    for a in soup.find_all("a", href=True):
        href = a["href"].lower()
        for platform, domains in platforms.items():
            if any(d in href for d in domains):
                socials[platform] = a["href"]
    return socials


def scrape_page(url: str) -> dict:
    """Fast HTTP scraper — works on most static sites."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "lxml")

        for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
            tag.decompose()

        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""

        meta = soup.find("meta", attrs={"name": "description"})
        meta_desc = meta.get("content", "") if meta else ""

        meta_kw = soup.find("meta", attrs={"name": "keywords"})
        keywords = meta_kw.get("content", "") if meta_kw else ""

        og_title = soup.find("meta", property="og:title")
        og_desc = soup.find("meta", property="og:description")
        og_title_text = og_title.get("content", "") if og_title else ""
        og_desc_text = og_desc.get("content", "") if og_desc else ""

        h1s = [h.get_text(strip=True) for h in soup.find_all("h1")][:5]
        h2s = [h.get_text(strip=True) for h in soup.find_all("h2")][:12]
        h3s = [h.get_text(strip=True) for h in soup.find_all("h3")][:12]

        paragraphs = [
            p.get_text(strip=True)
            for p in soup.find_all("p")
            if len(p.get_text(strip=True)) > 50
        ][:25]

        buttons = [
            b.get_text(strip=True)
            for b in soup.find_all(["button", "a"])
            if b.get_text(strip=True) and len(b.get_text(strip=True)) < 50
        ]
        cta_keywords = [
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
        ctas = [b for b in buttons if any(kw in b.lower() for kw in cta_keywords)][:10]

        base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        all_links = []
        for a in soup.find_all("a", href=True):
            href = a["href"]
            full = urljoin(base, href)
            if urlparse(full).netloc == urlparse(url).netloc:
                all_links.append(full)
        all_links = list(set(all_links))

        important_keywords = [
            "pricing",
            "price",
            "plan",
            "feature",
            "about",
            "product",
            "solution",
            "customer",
            "case-study",
            "blog",
            "integration",
        ]
        important_links = [
            l for l in all_links if any(kw in l.lower() for kw in important_keywords)
        ][:8]

        # Pricing signals
        full_text = clean_text(soup.get_text())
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

        return {
            "success": True,
            "url": url,
            "method": "http",
            "title": title,
            "meta_description": meta_desc,
            "og_title": og_title_text,
            "og_description": og_desc_text,
            "keywords": keywords,
            "h1s": h1s,
            "h2s": h2s,
            "h3s": h3s,
            "paragraphs": paragraphs,
            "ctas": ctas,
            "social_links": extract_social_links(soup),
            "emails": extract_emails(full_text),
            "important_links": important_links,
            "pricing_signals": pricing_signals,
            "full_text": full_text[:5000],
            "word_count": len(full_text.split()),
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "url": url,
            "error": "Website took too long to respond",
        }
    except requests.exceptions.ConnectionError:
        return {"success": False, "url": url, "error": "Could not connect to website"}
    except Exception as e:
        return {"success": False, "url": url, "error": str(e)}


def scrape_smart(url: str) -> dict:
    """
    Try fast HTTP scraper first.
    If content is thin (JS-heavy site), fall back to browser.
    """
    print(f"  🌐 Fast scraping: {url}")
    result = scrape_page(url)

    # Evaluate content quality
    word_count = len(result.get("full_text", "").split())
    has_headings = len(result.get("h2s", [])) >= 2
    has_paragraphs = len(result.get("paragraphs", [])) >= 3

    if result.get("success") and word_count > 300 and has_headings:
        print(
            f"  ✅ Fast scrape good: {word_count} words, "
            f"{len(result.get('h2s', []))} headings"
        )
        return result

    # Fall back to browser scraper
    print(f"  ⚠️  Thin content ({word_count} words) — switching to browser scraper")
    try:
        from browser_scraper import scrape_with_browser_sync

        browser_result = scrape_with_browser_sync(url)
        if browser_result.get("success"):
            word_count_b = len(browser_result.get("full_text", "").split())
            print(f"  ✅ Browser scrape: {word_count_b} words")
            # Keep social/email data from HTTP result if browser didn't get it
            if not browser_result.get("social_links") and result.get("social_links"):
                browser_result["social_links"] = result["social_links"]
            if not browser_result.get("emails") and result.get("emails"):
                browser_result["emails"] = result["emails"]
            return browser_result
    except Exception as e:
        print(f"  ⚠️  Browser scrape failed: {e} — using fast result")

    return result


def scrape_competitor(base_url: str) -> dict:
    """Main entry — smart scrape homepage + high-value subpages."""
    print(f"  🌐 Scraping homepage: {base_url}")
    homepage = scrape_smart(base_url)

    if not homepage.get("success"):
        return {"homepage": homepage, "subpages": {}}

    subpages = {}
    priority = [
        l
        for l in homepage.get("important_links", [])
        if any(k in l.lower() for k in ["pricing", "price", "plan", "feature"])
    ][:2]

    for link in priority:
        print(f"  🔍 Scraping subpage: {link}")
        sub = scrape_smart(link)
        if sub.get("success"):
            key = (
                "pricing"
                if any(k in link.lower() for k in ["pric", "plan"])
                else "features"
            )
            subpages[key] = sub

    return {"homepage": homepage, "subpages": subpages}
