
import requests
from bs4 import BeautifulSoup

URL = "https://agritech.tnau.ac.in/expert_system/paddy/Schemes.html"

response = requests.get(URL, timeout=60)
response.raise_for_status()

response.encoding = response.apparent_encoding

soup = BeautifulSoup(response.text, "html.parser")

sections = [
    "Tamil Nadu",
    "Kerala",
    "Karnataka",
    "Central Schemes"
]

print("HTTP Status:", response.status_code)

print("\n===== SECTION HEADINGS =====\n")

for tag in soup.find_all(True):

    text = " ".join(tag.get_text(" ", strip=True).split())

    if text in sections:

        print("Section:", text)
        print("HTML Tag:", tag.name)
        print("Attributes:", tag.attrs)
        print("Parent Tag:", tag.parent.name)
        print("HTML:", str(tag)[:500])
        print("-" * 60)

print("\n===== HTML ANCHORS =====\n")

for tag in soup.find_all(["a"]):

    if tag.get("name") or tag.get("id"):
        print(tag)
