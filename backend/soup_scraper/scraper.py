import requests
from bs4 import BeautifulSoup
import time
import pandas as pd
import re
import json
from typing import Optional, Tuple, Dict, List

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
DETAIL_SLEEP_SECONDS = 1.5
MIN_PRICE_ZL = 50.0
PRICE_RE = re.compile(r"(\d{1,3}(?:[\s\u00a0\u202f]\d{3})*(?:[.,]\d{2})?)\s*zł")


def _fetch_soup(url: str, params: Optional[Dict[str, object]] = None) -> BeautifulSoup:
    """Fetch a URL and return parsed HTML as BeautifulSoup object."""
    response = requests.get(url, headers=HEADERS, params=params, timeout=15)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def _parse_address_and_district(address_str: str) -> Tuple[str, str]:
    """Split address into (main_address, district)."""
    parts = [p.strip() for p in address_str.split(",")]
    if len(parts) >= 2:
        district = parts[-1]
        main_address = ", ".join(parts[:-1])
        return main_address, district
    return address_str, "Unknown"


def _parse_price_value(raw_price: object) -> Optional[float]:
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


def _price_range_from_values(values: List[object]) -> Tuple[float, float]:
    """Return (min_price, max_price) from raw price values."""
    prices = []
    for value in values:
        price = _parse_price_value(value)
        if price is not None and price >= MIN_PRICE_ZL:
            prices.append(price)
    if not prices:
        return 0.0, 0.0
    return min(prices), max(prices)


def _get_price_range_from_details(url: str) -> Tuple[float, float]:
    """Extract (min_price, max_price) from a salon detail page."""
    soup = _fetch_soup(url)
    full_text = soup.get_text(" ")
    return _price_range_from_values(PRICE_RE.findall(full_text))


def _extract_listings_from_ld_json(soup: BeautifulSoup) -> List[Dict[str, object]]:
    """Extract salon listings with prices and ratings from Booksy JSON-LD data."""
    results: List[Dict[str, object]] = []
    scripts = soup.find_all("script", {"type": "application/ld+json"})
    for script in scripts:
        raw = script.string
        if not raw:
            continue
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            continue

        data_items = data if isinstance(data, list) else [data]
        for item in data_items:
            if item.get("@type") != "ItemList":
                continue
            for entry in item.get("itemListElement", []):
                salon = entry.get("item", {})
                name = salon.get("name")
                url = salon.get("url")
                address = salon.get("address", {})
                street_address = address.get("streetAddress", "")

                rating = 0.0
                review_count = 0
                aggregate = salon.get("aggregateRating", {})
                if aggregate:
                    rating = float(aggregate.get("ratingValue", 0) or 0)
                    review_count = int(aggregate.get("reviewCount", 0) or 0)

                prices = []
                for offer in salon.get("makesOffer", []) or []:
                    prices.append(offer.get("price"))
                prices.extend(PRICE_RE.findall(salon.get("priceRange") or ""))
                min_price, max_price = _price_range_from_values(prices)

                if not name or not street_address or not url:
                    continue

                main_address, district = _parse_address_and_district(street_address)

                results.append(
                    {
                        "name": name,
                        "address": main_address,
                        "district": district,
                        "min_price": min_price,
                        "max_price": max_price,
                        "rating": round(rating, 1),
                        "review_count": review_count,
                        "url": url,
                    }
                )

    return results


def scrape_booksy(
    base_url: str, max_pages: int = 10, max_salons: int = 100
) -> List[Dict[str, object]]:
    all_salons: List[Dict[str, object]] = []
    seen_urls = set()

    for page in range(1, max_pages + 1):
        if len(all_salons) >= max_salons:
            break

        print(f"--- Fetching Page {page} ---")
        soup = _fetch_soup(
            base_url, params={"businessesPage": page, "locationHash": LOCATION_HASH}
        )

        listings = _extract_listings_from_ld_json(soup)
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
                salon_entry = item
                name = str(salon_entry.get("name", "Unknown"))
                district = str(salon_entry.get("district", "Unknown"))
                detail_min, detail_max = _get_price_range_from_details(detail_url)
                merged_min, merged_max = _price_range_from_values(
                    [
                        salon_entry.get("min_price", 0),
                        salon_entry.get("max_price", 0),
                        detail_min,
                        detail_max,
                    ]
                )
                salon_entry["min_price"] = merged_min
                salon_entry["max_price"] = merged_max
                all_salons.append(salon_entry)
                print(f"Added: {name} in {district}")
                time.sleep(DETAIL_SLEEP_SECONDS)

            except Exception as e:
                print(f"Error parsing item: {e}")
                continue

    return all_salons


if __name__ == "__main__":
    for target in SCRAPE_TARGETS:
        print(f"\n=== Scraping: {target['category']} ===")
        data = scrape_booksy(base_url=target["url"], max_pages=10, max_salons=100)
        df = pd.DataFrame(data)
        df["category"] = target["category"]
        df.to_csv(f"{target['name']}.csv", index=False, encoding="utf-8-sig")
        print(f"Saved {len(df)} entries to {target['name']}.csv")
