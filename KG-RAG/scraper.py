
import sys
import requests
import json
import time

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from pathlib import Path
from datetime import datetime

# Support Tamil characters in Windows terminal
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")


# ==========================================
# CONFIGURATION
# ==========================================

BASE_URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

SCHEME_LINK_PATTERN = "scheme_details.php?id="

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

# True  = Extract only 3 schemes for testing
# False = Extract all schemes
TEST_MODE = False
TEST_LIMIT = 3

REQUEST_DELAY = 2

session = requests.Session()


# ==========================================
# FETCH WEBPAGE
# ==========================================

def get_soup(url):

    response = session.get(url, timeout=60)
    response.raise_for_status()

    soup = BeautifulSoup(
        response.content,
        "html.parser"
    )

    return soup


# ==========================================
# EXTRACT INDIVIDUAL SCHEME LINKS
# ==========================================

def extract_scheme_links():

    soup = get_soup(BASE_URL)

    schemes = []
    visited = set()

    links = soup.find_all("a", href=True)

    for link in links:

        href = link["href"].strip()

        # Ignore unrelated hyperlinks
        if SCHEME_LINK_PATTERN not in href:
            continue

        scheme_name = link.get_text(
            " ",
            strip=True
        )

        scheme_url = urljoin(BASE_URL, href)

        # Allow only government website links
        if urlparse(scheme_url).netloc != \
                urlparse(BASE_URL).netloc:
            continue

        # Ignore duplicate links
        if scheme_url in visited:
            continue

        visited.add(scheme_url)

        schemes.append({
            "scheme_name": scheme_name,
            "source_url": scheme_url
        })

    return schemes


# ==========================================
# EXTRACT INDIVIDUAL SCHEME DETAILS
# ==========================================

def extract_scheme_details(scheme):

    soup = get_soup(scheme["source_url"])

    # Remove unwanted HTML elements
    for tag in soup.select(
        "script, style, nav, header, footer, "
        "noscript, iframe"
    ):
        tag.decompose()

    # Identify main content area
    content = (
        soup.find(id="main")
        or soup.find("main")
        or soup.find("article")
        or soup.body
        or soup
    )

    # Extract readable text
    text = content.get_text(
        separator="\n",
        strip=True
    )

    # Remove empty lines
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    cleaned_text = "\n".join(lines)

    return {
        "scheme_name": scheme["scheme_name"],
        "source_url": scheme["source_url"],
        "content": cleaned_text,
        "character_count": len(cleaned_text),
        "scraped_at": datetime.now().isoformat()
    }


# ==========================================
# SAVE JSON WITH TAMIL CHARACTER SUPPORT
# ==========================================

def save_json(data, filename):

    file_path = DATA_DIR / filename

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return file_path


# ==========================================
# MAIN PROGRAM
# ==========================================

def main():

    print("=" * 60)
    print("TAMIL NADU GOVERNMENT SCHEME SCRAPER")
    print("=" * 60)

    print("\nExtracting scheme links...")

    scheme_links = extract_scheme_links()

    print(
        f"Total schemes found: {len(scheme_links)}"
    )

    save_json(
        scheme_links,
        "scheme_links.json"
    )

    if not scheme_links:

        print("No scheme links found.")
        return

    # Limit extraction during initial testing
    if TEST_MODE:

        scheme_links = scheme_links[:TEST_LIMIT]

        print(
            f"TEST MODE: Processing "
            f"{len(scheme_links)} schemes only."
        )

    all_schemes = []
    failed_schemes = []

    # Visit each individual scheme page
    for index, scheme in enumerate(scheme_links, 1):

        print("\n" + "-" * 60)

        print(
            f"[{index}/{len(scheme_links)}] "
            f"{scheme['scheme_name']}"
        )

        print(f"URL: {scheme['source_url']}")

        try:

            details = extract_scheme_details(scheme)

            all_schemes.append(details)

            print(
                f"Extracted characters: "
                f"{details['character_count']}"
            )

            print("Status: SUCCESS")

            # Save after every successful extraction
            save_json(
                all_schemes,
                "schemes.json"
            )

        except Exception as error:

            print(f"Status: FAILED - {error}")

            failed_schemes.append({
                "scheme_name": scheme["scheme_name"],
                "source_url": scheme["source_url"],
                "error": str(error)
            })

        time.sleep(REQUEST_DELAY)

    save_json(all_schemes, "schemes.json")
    save_json(failed_schemes, "failed_schemes.json")

    print("\n" + "=" * 60)
    print("SCRAPING COMPLETED")
    print("=" * 60)

    print(f"Successfully extracted: {len(all_schemes)}")
    print(f"Failed: {len(failed_schemes)}")

    print("\nGenerated files:")
    print("data/scheme_links.json")
    print("data/schemes.json")
    print("data/failed_schemes.json")


if __name__ == "__main__":
    main()
