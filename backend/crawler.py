import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from retry import with_retry, safe_execute

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Pages worth scraping for competitive intelligence
HIGH_VALUE_PAGES = [
    "pricing",
    "price",
    "plans",
    "plan",
    "features",
    "feature",
    "product",
    "products",
    "about",
    "about-us",
    "company",
    "team",
    "customers",
    "case-studies",
    "testimonials",
    "integrations",
    "solutions",
    "enterprise",
    "blog",
    "changelog",
    "roadmap",
]


def get_all_links(url: str) -> list:
    """Get all internal links from a page"""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(resp.content, "lxml")
        base = f"{urlparse(url).scheme}://{urlparse(url).netloc}"
        links = []
        for a in soup.find_all("a", href=True):
            full = urljoin(base, a["href"])
            if urlparse(full).netloc == urlparse(url).netloc:
                links.append(full)
        return list(set(links))
    except Exception:
        return []


def score_url(url: str) -> int:
    """Score a URL by how valuable it is for competitor intel"""
    score = 0
    url_lower = url.lower()
    for keyword in HIGH_VALUE_PAGES:
        if keyword in url_lower:
            score += 10
    # Prefer shorter URLs (main pages, not deep blog posts)
    path_depth = url.count("/") - 2
    score -= path_depth * 2
    return score


def smart_crawl(base_url: str, max_pages: int = 5) -> dict:
    """
    Intelligently crawl a competitor site.
    Scores every link and visits the most valuable ones first.
    """
    print(f"\n🕷️  Smart crawler starting on: {base_url}")

    # Get all links from homepage
    all_links = safe_execute(
        lambda: get_all_links(base_url), fallback=[], label="Link discovery"
    )
    print(f"  📋 Found {len(all_links)} internal links")

    # Score and sort
    scored = sorted(
        [(url, score_url(url)) for url in all_links], key=lambda x: x[1], reverse=True
    )

    # Pick top pages (excluding homepage)
    top_pages = [
        url
        for url, score in scored
        if score > 0 and url.rstrip("/") != base_url.rstrip("/")
    ][:max_pages]

    print(f"  🎯 Selected {len(top_pages)} high-value pages to crawl")

    crawled = {}
    for page_url in top_pages:
        # Detect page type
        page_type = "other"
        for keyword in HIGH_VALUE_PAGES:
            if keyword in page_url.lower():
                page_type = keyword
                break

        print(f"  🔍 Crawling [{page_type}]: {page_url}")

        def fetch_page(url=page_url):
            resp = requests.get(url, headers=HEADERS, timeout=10)
            soup = BeautifulSoup(resp.content, "lxml")
            for tag in soup(["script", "style", "nav", "footer"]):
                tag.decompose()
            text = " ".join(soup.get_text().split())
            headings = [
                h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"])
            ][:15]
            return {
                "url": url,
                "page_type": page_type,
                "text": text[:3000],
                "headings": headings,
            }

        result = safe_execute(fetch_page, fallback=None, label=f"Crawl {page_url}")
        if result:
            crawled[page_type] = result

    print(f"  ✅ Crawled {len(crawled)} pages successfully")
    return crawled


def build_deep_context(homepage_data: dict, crawled_pages: dict) -> str:
    """Combine homepage + crawled pages into rich AI context"""
    context = f"""
HOMEPAGE:
Title: {homepage_data.get('title', '')}
Meta: {homepage_data.get('meta_description', '')}
H1s: {', '.join(homepage_data.get('h1s', []))}
H2s: {', '.join(homepage_data.get('h2s', []))}
CTAs: {', '.join(homepage_data.get('ctas', []))}
Content: {homepage_data.get('full_text', '')[:2500]}
"""

    for page_type, page_data in crawled_pages.items():
        context += f"""
{page_type.upper()} PAGE ({page_data['url']}):
Headings: {', '.join(page_data.get('headings', []))}
Content: {page_data.get('text', '')[:2000]}
"""

    return context.strip()
