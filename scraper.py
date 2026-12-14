import csv
import re
import time
from dataclasses import dataclass, asdict
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
START_URL = "https://books.toscrape.com/catalogue/page-1.html"
MAX_PAGES = 5  # Configurable page limit
REQUEST_DELAY = 0.5  # Polite rate-limiting in seconds

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
}

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


@dataclass
class ProductRecord:
    sku_slug: str
    title: str
    price_gbp: float
    in_stock: bool
    rating: int
    product_url: str


def fetch_page(url: str, retries: int = 3) -> BeautifulSoup | None:
    """Fetches a URL with basic retry and backoff handling."""
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            resp.encoding = "utf-8"
            return BeautifulSoup(resp.text, "html.parser")
        except requests.RequestException as exc:
            print(f"[Attempt {attempt}/{retries}] Failed to fetch {url}: {exc}")
            if attempt < retries:
                time.sleep(attempt * 1.5)
    return None


def parse_price(raw_price: str) -> float:
    cleaned = re.sub(r"[^\d.]", "", raw_price)
    return float(cleaned) if cleaned else 0.0


def parse_products(soup: BeautifulSoup, page_url: str) -> list[ProductRecord]:
    records: list[ProductRecord] = []
    cards = soup.select("article.product_pod")

    for card in cards:
        title_tag = card.select_one("h3 a")
        price_tag = card.select_one("p.price_color")
        stock_tag = card.select_one("p.instock.availability")
        rating_tag = card.select_one("p.star-rating")

        if not (title_tag and price_tag):
            continue

        title = title_tag.get("title", "").strip()
        rel_href = title_tag.get("href", "")
        full_url = urljoin(page_url, rel_href)
        sku_slug = rel_href.split("/")[-2] if "/" in rel_href else title.lower()

        price_val = parse_price(price_tag.get_text(strip=True))
        stock_text = stock_tag.get_text(strip=True).lower() if stock_tag else ""
        in_stock = "in stock" in stock_text

        rating_classes = rating_tag.get("class", []) if rating_tag else []
        rating_word = next((c for c in rating_classes if c in RATING_MAP), "")
        rating_num = RATING_MAP.get(rating_word, 0)

        records.append(
            ProductRecord(
                sku_slug=sku_slug,
                title=title,
                price_gbp=price_val,
                in_stock=in_stock,
                rating=rating_num,
                product_url=full_url,
            )
        )

    return records


def scrape_catalog(start_url: str, max_pages: int) -> list[ProductRecord]:
    current_url: str | None = start_url
    seen_slugs: set[str] = set()
    all_records: list[ProductRecord] = []
    page_num = 1

    while current_url and page_num <= max_pages:
        print(f"Scraping page {page_num}: {current_url}")
        soup = fetch_page(current_url)
        if not soup:
            break

        page_records = parse_products(soup, current_url)
        for item in page_records:
            if item.sku_slug not in seen_slugs:
                seen_slugs.add(item.sku_slug)
                all_records.append(item)

        next_btn = soup.select_one("li.next a")
        current_url = urljoin(current_url, next_btn["href"]) if next_btn else None
        page_num += 1
        time.sleep(REQUEST_DELAY)

    return all_records


def export_to_csv(records: list[ProductRecord], filename: str = "catalog_export.csv"):
    if not records:
        print("No records to export.")
        return

    fieldnames = list(asdict(records[0]).keys())
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for record in records:
            writer.writerow(asdict(record))

    print(f"Exported {len(records)} deduplicated products to {filename}")


if __name__ == "__main__":
    products = scrape_catalog(START_URL, MAX_PAGES)
    export_to_csv(products)
