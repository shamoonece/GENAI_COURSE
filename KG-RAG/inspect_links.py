import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Enable UTF-8 encoding for Tamil characters
sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")

BASE_URL = "https://www.tn.gov.in/scheme_list.php?dep_id=Mg=="

response = requests.get(BASE_URL, timeout=60)
response.raise_for_status()

print("Status Code:", response.status_code)
print("Final URL:", response.url)
print("Content Size:", len(response.content))

soup = BeautifulSoup(response.content, "html.parser")

print("Page Title:", soup.title.get_text() if soup.title else "None")

# Save HTML with UTF-8 encoding
with open("website.html", "w", encoding="utf-8") as file:
    file.write(soup.prettify())

links = soup.find_all("a", href=True)

print("Total Hyperlinks:", len(links))
print("=" * 80)

# Save extracted links with Tamil character support
with open("links_output.txt", "w", encoding="utf-8") as file:

    for index, link in enumerate(links, 1):

        name = link.get_text(" ", strip=True)
        href = link["href"]
        full_url = urljoin(response.url, href)

        output = (
            f"Link No: {index}\n"
            f"Name   : {name}\n"
            f"Href   : {href}\n"
            f"URL    : {full_url}\n"
            f"{'=' * 80}\n"
        )

        # Display in terminal
        print(output)

        # Write to text file
        file.write(output)

print("Extraction completed successfully.")
print("Output saved to links_output.txt")
print("HTML saved to website.html")