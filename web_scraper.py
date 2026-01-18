import requests
import pandas as pd
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time

BASE_URL = "https://ringgitplus.com"
LISTING_URL = "https://ringgitplus.com/en/credit-card/"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; CreditCardScraper/1.0)"
}

DETAIL_SECTIONS = [
    "summary",
    "cashback",
    "premium",
    "balance-transfer",
    "easy_payment_plan",
    "fees",
    "requirements",
    "features",
    "review"
]


def get_soup(url):
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def scrape_card_details(card_url):
    soup = get_soup(card_url)
    details = {}

    for section_id in DETAIL_SECTIONS:
        section = soup.find("section", id=section_id)
        if section:
            # Remove scripts/styles for clean text
            for tag in section(["script", "style"]):
                tag.decompose()

            details[section_id] = section.get_text(" ", strip=True)
        else:
            details[section_id] = None

    return details


def scrape_credit_cards():
    soup = get_soup(LISTING_URL)
    cards = []

    for li in soup.select("ul.Products.CRCD li"):
        card = {}

        # Name & URL
        title = li.find("h3")
        if not title or not title.a:
            continue

        card["Name"] = title.a.get_text(strip=True)
        card["URL"] = urljoin(BASE_URL, title.a["href"])

        # Image
        img = li.find("img")
        card["Image URL"] = img["src"] if img else None

        # Listing details
        details = {}
        dl = li.find("dl")
        if dl:
            for dt, dd in zip(dl.find_all("dt"), dl.find_all("dd")):
                details[dt.get_text(strip=True)] = dd.get_text(" ", strip=True)

        card["Min Income"] = details.get("Min. Income")
        card["Annual Fee"] = details.get("Annual Fee")
        card["Cashback Summary"] = details.get("Cashback")

        # Visit detail page
        try:
            print(f"Scraping details: {card['Name']}")
            page_details = scrape_card_details(card["URL"])
            card.update(page_details)
            time.sleep(1)  # polite delay
        except Exception as e:
            print(f"Failed to scrape {card['Name']}: {e}")

        cards.append(card)

    return cards


if __name__ == "__main__":
    data = scrape_credit_cards()
    df = pd.DataFrame(data)

    output_file = "ringgitplus_credit_cards_full.xlsx"
    df.to_excel(output_file, index=False)

    print(f"Saved {len(df)} records to {output_file}")
