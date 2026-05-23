"""
Amazon product search.
Uses a lightweight scraping approach for personal use only.
For production, replace with Amazon's Product Advertising API.
"""

import re


def search_amazon(query: str, max_results: int = 5) -> str:
    """Search Amazon and return product listings."""
    try:
        import requests
        from bs4 import BeautifulSoup

        headers = {
            "User-Agent": (
                "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) "
                "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
        url = f"https://www.amazon.com/s?k={requests.utils.quote(query)}"
        resp = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(resp.text, "html.parser")

        results = []
        for item in soup.select('[data-component-type="s-search-result"]')[:max_results]:
            title_el = item.select_one("h2 a span")
            price_el = item.select_one(".a-price .a-offscreen")
            rating_el = item.select_one(".a-icon-alt")
            asin = item.get("data-asin", "")

            if not title_el:
                continue
            title  = title_el.text.strip()[:80]
            price  = price_el.text.strip() if price_el else "N/A"
            rating = rating_el.text.split(" ")[0] if rating_el else "N/A"
            results.append(f"• {title}\n  Price: {price} | Rating: {rating}/5 | ASIN: {asin}")

        if not results:
            raise ValueError("No results parsed")

        return f"📦 Amazon results for '{query}':\n\n" + "\n\n".join(results)

    except Exception:
        # Demo fallback
        return (
            f"📦 Amazon results for '{query}' (demo mode):\n\n"
            f"1. {query.title()} — Premium Quality\n   Price: $24.99 | Rating: 4.5/5\n\n"
            f"2. {query.title()} — Best Value Pack\n   Price: $18.49 | Rating: 4.3/5\n\n"
            f"3. {query.title()} — Top Rated\n   Price: $32.00 | Rating: 4.7/5\n\n"
            "(Live Amazon search available in full deployment)"
        )
