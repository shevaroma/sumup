import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
import re
import json
from collections.abc import Mapping
from typing import Any

SCRAPE_TARGETS = [
    {
        "url": "https://booksy.com/pl-pl/s/barber-shop/3_warszawa",
        "name": "warsaw_barbers",
        "category": "barber_shop",
    },
    {
        "url": "https://booksy.com/pl-pl/s/salon-kosmetyczny/3_warszawa",
        "name": "warsaw_salons",
        "category": "salon_kosmetyczny",
    },
]
LOCATION_HASH = "here:cm:namedplace:20627780"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
}
DETAIL_SLEEP_SECONDS = 1
MIN_PRICE_ZL = 50.0
PRICE_RE = re.compile(r"(\d{1,3}(?:[\s\u00a0\u202f]\d{3})*(?:[.,]\d{2})?)\s*zł")


def _fetch_html(url: str, params: dict[str, str] | None = None) -> str:
    """Fetch a URL and return its HTML."""
    response = requests.get(url, headers=HEADERS, params=params, timeout=15)
    response.raise_for_status()
    return response.text


def _parse_address_and_district(address_str: str) -> tuple[str, str]:
    """Split address into (main_address, district)."""
    parts = [p.strip() for p in address_str.split(",")]
    if len(parts) >= 2:
        district = parts[-1]
        main_address = ", ".join(parts[:-1])
        return main_address, district
    return address_str, "Unknown"


def _parse_price_value(raw_price: object) -> float | None:
    """Convert price value into a float."""
    if isinstance(raw_price, (int, float)):
        return float(raw_price)
    if not isinstance(raw_price, str):
        return None
    normalized = re.sub(r"\s+", "", raw_price).replace(",", ".")
    try:
        return float(normalized)
    except ValueError:
        return None


def _price_range_from_values(values: list[object]) -> tuple[float, float]:
    """Return (min_price, max_price) from raw price values."""
    prices = []
    for value in values:
        price = _parse_price_value(value)
        if price is not None and price >= MIN_PRICE_ZL:
            prices.append(price)
    if not prices:
        return 0.0, 0.0
    return min(prices), max(prices)


def _get_price_range_from_details(url: str) -> tuple[float, float]:
    """Extract (min_price, max_price) from a salon detail page."""
    soup = BeautifulSoup(_fetch_html(url), "html.parser")
    full_text = soup.get_text(" ")
    return _price_range_from_values(PRICE_RE.findall(full_text))


def _extract_json_ld(html: str) -> list[dict[str, Any]]:
    """Extract JSON-LD objects from HTML."""
    soup = BeautifulSoup(html, "html.parser")
    objects: list[dict[str, Any]] = []
    scripts = soup.find_all("script", {"type": "application/ld+json"})

    for script in scripts:
        raw = script.string
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict):
                    objects.append(item)
        elif isinstance(data, dict):
            objects.append(data)

    return objects


def _extract_prices_from_salon(salon: Mapping[str, Any]) -> tuple[float, float]:
    """Extract and normalize price range from a salon JSON-LD entry."""
    offers = salon.get("makesOffer", []) or []
    prices = [offer.get("price") for offer in offers if isinstance(offer, dict)]
    price_range = salon.get("priceRange")
    prices.extend(PRICE_RE.findall(str(price_range or "")))
    return _price_range_from_values(prices)  # type: ignore


def _extract_rating(salon: Mapping[str, Any]) -> tuple[float, int]:
    """Extract rating and review count from a salon JSON-LD entry."""
    aggregate = salon.get("aggregateRating", {}) or {}
    if not isinstance(aggregate, dict):
        aggregate = {}
    rating = float(aggregate.get("ratingValue", 0) or 0)
    review_count = int(aggregate.get("reviewCount", 0) or 0)
    return rating, review_count


def _parse_salon_entry(entry: Mapping[str, Any]) -> dict[str, object] | None:
    """Parse a single ItemList entry into a normalized salon dict."""
    salon = entry.get("item", {})
    if not isinstance(salon, dict):
        return None
    name = salon.get("name")
    url = salon.get("url")
    address = salon.get("address", {})
    if not isinstance(address, dict):
        address = {}
    street_address = address.get("streetAddress", "")
    if not name or not street_address or not url:
        return None
    rating, review_count = _extract_rating(salon)
    min_price, max_price = _extract_prices_from_salon(salon)
    main_address, district = _parse_address_and_district(street_address)
    return {
        "name": name,
        "address": main_address,
        "district": district,
        "min_price": min_price,
        "max_price": max_price,
        "rating": round(rating, 1),
        "review_count": review_count,
        "url": url,
    }


def _parse_salons(json_ld: list[dict[str, Any]]) -> list[dict[str, object]]:
    """Parse salon listings from Booksy JSON-LD data."""
    results: list[dict[str, object]] = []
    for item in json_ld:
        if item.get("@type") != "ItemList":
            continue
        for entry in item.get("itemListElement", []) or []:
            if not isinstance(entry, dict):
                continue
            parsed = _parse_salon_entry(entry)
            if parsed:
                results.append(parsed)
    return results


def scrape_booksy(
    base_url: str, max_pages: int = 10, max_salons: int = 100
) -> list[dict[str, object]]:
    all_salons: list[dict[str, object]] = []
    seen_urls = set()
    for page in range(1, max_pages + 1):
        if len(all_salons) >= max_salons:
            break
        print(f"--- Fetching Page {page} ---")
        html = _fetch_html(
            base_url,
            params={"businessesPage": str(page), "locationHash": LOCATION_HASH},
        )
        json_ld = _extract_json_ld(html)
        listings = _parse_salons(json_ld)
        if not listings:
            print("No listings found in ld+json; page structure may have changed.")
            break
        for item in listings:
            if len(all_salons) >= max_salons:
                break
            try:
                detail_url = str(item.get("url", ""))
                if not detail_url:
                    continue
                if detail_url in seen_urls:
                    continue
                seen_urls.add(detail_url)

                detail_min, detail_max = _get_price_range_from_details(detail_url)
                merged_min, merged_max = _price_range_from_values(
                    [
                        item.get("min_price", 0),
                        item.get("max_price", 0),
                        detail_min,
                        detail_max,
                    ]
                )
                item["min_price"] = merged_min
                item["max_price"] = merged_max
                all_salons.append(item)
                name = str(item.get("name", "Unknown"))
                district = str(item.get("district", "Unknown"))
                print(f"Added: {name} in {district}")
                time.sleep(DETAIL_SLEEP_SECONDS)
            except Exception as e:
                print(f"Error parsing item: {e}")
                continue
    return all_salons


def main() -> None:
    for target in SCRAPE_TARGETS:
        print(f"\n=== Scraping: {target['category']} ===")
        data = scrape_booksy(base_url=target["url"], max_pages=10, max_salons=100)
        df = pd.DataFrame(data)
        df["category"] = target["category"]
        df.to_csv(f"{target['name']}.csv", index=False, encoding="utf-8-sig")
        print(f"Saved {len(df)} entries to {target['name']}.csv")


if __name__ == "__main__":
    main()
