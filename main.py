import requests
from bs4 import BeautifulSoup
import logging
import json
import time
import os
from datetime import datetime


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


USER_AGENT = "PythonDataCollector/1.0"
MAX_RETRIES = 3
BACKOFF_FACTOR = 2
OUTPUT_FILE = "output.json"

HEADERS = {
    "User-Agent": USER_AGENT
}

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")



def make_request(url, params=None):
    retries = 0

    while retries < MAX_RETRIES:
        try:
            response = requests.get(
                url,
                headers=HEADERS,
                params=params,
                timeout=10
            )

            # Rate limit handling (GitHub)
            if response.status_code == 403:
                logger.warning("Rate limit hit. Waiting before retry...")
                time.sleep(10)

            response.raise_for_status()
            return response

        except requests.exceptions.RequestException as e:
            wait_time = BACKOFF_FACTOR ** retries
            logger.error(f"Request failed: {e}. Retrying in {wait_time}s...")
            time.sleep(wait_time)
            retries += 1

    logger.error(f"Failed after {MAX_RETRIES} retries: {url}")
    return None



def scrape_quotes():
    logger.info("Starting quote scraping...")
    quotes = []
    page = 1

    while True:
        url = f"https://quotes.toscrape.com/page/{page}/"
        response = make_request(url)

        if not response:
            break

        soup = BeautifulSoup(response.text, "html.parser")
        quote_blocks = soup.find_all("div", class_="quote")

        if not quote_blocks:
            break

        for block in quote_blocks:
            text = block.find("span", class_="text").get_text(strip=True)
            author = block.find("small", class_="author").get_text(strip=True)
            author_url = block.find("a")["href"]

            quotes.append({
                "text": text,
                "author": author,
                "author_url": f"https://quotes.toscrape.com{author_url}"
            })

        logger.info(f"Scraped page {page}")
        page += 1

    logger.info(f"Total quotes collected: {len(quotes)}")
    return quotes



def fetch_github_repos():
    logger.info("Fetching GitHub repositories...")
    repos = []
    page = 1

    base_url = "https://api.github.com/search/repositories"

    headers = HEADERS.copy()
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    while True:
        params = {
            "q": "language:python",
            "sort": "stars",
            "order": "desc",
            "page": page,
            "per_page": 30
        }

        response = make_request(base_url, params=params)

        if not response:
            break

        data = response.json()
        items = data.get("items", [])

        if not items:
            break

        for repo in items:
            repos.append({
                "name": repo.get("name"),
                "owner": repo.get("owner", {}).get("login"),
                "stars": repo.get("stargazers_count"),
                "url": repo.get("html_url")
            })

        logger.info(f"Fetched GitHub page {page}")
        page += 1

        # Prevent infinite loop (safe cap)
        if page > 3:
            break

    logger.info(f"Total repos collected: {len(repos)}")
    return repos



def main():
    failures = 0

    quotes = scrape_quotes()
    if not quotes:
        failures += 1

    repos = fetch_github_repos()
    if not repos:
        failures += 1

    final_output = {
        "quotes": quotes,
        "github_repos": repos,
        "meta": {
            "run_time": datetime.utcnow().isoformat(),
            "total_quotes": len(quotes),
            "total_repos": len(repos),
            "failures": failures
        }
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(final_output, f, indent=4)

    logger.info(f"Data written to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
