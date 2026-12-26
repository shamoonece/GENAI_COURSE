import requests
import re
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from pathlib import Path
from datetime import datetime

# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

URL = (
    "https://agritech.tnau.ac.in/"
    "expert_system/paddy/Schemes.html"
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_FILE = DATA_DIR / "tn_agri_schemes.md"

DATA_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Fetch website content
# --------------------------------------------------

print("Fetching TNAU Agritech website...")

response = requests.get(
    URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=60
)

response.raise_for_status()
response.encoding = response.apparent_encoding

print(f"HTTP Status Code: {response.status_code}")

# --------------------------------------------------
# 3. Parse HTML
# --------------------------------------------------

soup = BeautifulSoup(response.text, "html.parser")

for tag in soup.find_all(
    ["script", "style", "noscript", "iframe", "img"]
):
    tag.decompose()

# --------------------------------------------------
# 4. Remove outer layout tables
# --------------------------------------------------

print("\nCleaning nested HTML tables...")

layout_tables = [
    table for table in soup.find_all("table")
    if table.find("table")
]

for table in layout_tables:

    # Unwrap only rows and cells belonging to
    # the current layout table.
    for tag in table.find_all(
        ["td", "th", "tr", "tbody", "thead", "tfoot"]
    ):
        if tag.find_parent("table") is table:
            tag.insert_before("\n")
            tag.unwrap()

    table.unwrap()

print(f"Layout tables removed: {len(layout_tables)}")

# --------------------------------------------------
# 5. Identify actual section headings
# --------------------------------------------------

section_names = [
    "Tamil Nadu",
    "Kerala",
    "Karnataka",
    "Central Schemes"
]

section_markers = {
    "Tamil Nadu": "TNAUSECTIONTAMILNADU",
    "Kerala": "TNAUSECTIONKERALA",
    "Karnataka": "TNAUSECTIONKARNATAKA",
    "Central Schemes": "TNAUSECTIONCENTRAL"
}

found_sections = set()

print("\nIdentifying geographical sections...")

for tag in soup.find_all("font"):

    text = " ".join(
        tag.get_text(" ", strip=True).split()
    )

    color = tag.get("color", "").lower()

    if text not in section_names:
        continue

    if text == "Central Schemes":
        if color != "#ffff1f":
            continue
    else:
        if color != "#663300":
            continue

    if text in found_sections:
        raise ValueError(f"Duplicate section: {text}")

    # Replace old HTML font tag with a proper heading.
    heading = soup.new_tag("h2")
    heading.string = section_markers[text]

    tag.replace_with(heading)

    found_sections.add(text)

    print(f"Section identified: {text}")

missing = set(section_names) - found_sections

if missing:
    raise ValueError(f"Missing sections: {missing}")

# --------------------------------------------------
# 6. Convert HTML to Markdown
# --------------------------------------------------

print("\nConverting HTML into Markdown...")

markdown_content = md(
    str(soup.body or soup),
    heading_style="ATX",
    strip=["a"]
)

# Save intermediate content for troubleshooting.
(DATA_DIR / "structured_content.md").write_text(
    markdown_content,
    encoding="utf-8"
)

# --------------------------------------------------
# 7. Extract geographical sections
# --------------------------------------------------

tn_marker = section_markers["Tamil Nadu"]
kerala_marker = section_markers["Kerala"]
karnataka_marker = section_markers["Karnataka"]
central_marker = section_markers["Central Schemes"]

tn_start = markdown_content.find(tn_marker)
kerala_start = markdown_content.find(kerala_marker)
karnataka_start = markdown_content.find(karnataka_marker)
central_start = markdown_content.find(central_marker)

# Print positions for troubleshooting
print("\n===== SECTION POSITIONS =====")

print(f"Tamil Nadu      : {tn_start}")
print(f"Kerala          : {kerala_start}")
print(f"Karnataka       : {karnataka_start}")
print(f"Central Schemes : {central_start}")

# Validate section boundaries
if not (
    0 <= tn_start
    < kerala_start
    < karnataka_start
    < central_start
):
    raise ValueError(
        "Invalid section boundaries. "
        "Inspect data/structured_content.md"
    )

# Extract Tamil Nadu schemes
tn_content = markdown_content[
    tn_start + len(tn_marker):
    kerala_start
]

# Extract Central Government schemes
central_content = markdown_content[
    central_start + len(central_marker):
]

print("\nTamil Nadu schemes extracted.")
print("Central Government schemes extracted.")
print("Kerala and Karnataka sections excluded.")

# --------------------------------------------------
# 8. Clean Markdown content
# --------------------------------------------------

def clean_content(content):

    content = content.replace("\xa0", " ")

    # Remove navigation-only lines.
    content = re.sub(
        r"(?im)^[\s|*]*Top[\s|*]*$",
        "\n",
        content
    )

    # Remove copyright information.
    content = re.sub(
        r"(?im)^.*Copyright.*$",
        "",
        content
    )

    # Remove empty table rows.
    content = re.sub(
        r"(?m)^[ \t]*\|[ \t|]*\|[ \t]*$",
        "",
        content
    )

    # Remove incomplete heading markers.
    content = re.sub(
        r"(?m)^[ \t]*#{1,6}[ \t]*$",
        "",
        content
    )

    # Remove excessive whitespace.
    content = re.sub(
        r"[ \t]{2,}",
        " ",
        content
    )

    content = re.sub(
        r"\n{3,}",
        "\n\n",
        content
    )

    return content.strip()


tn_content = clean_content(tn_content)
central_content = clean_content(central_content)

if not tn_content or not central_content:
    raise ValueError("Extracted section is empty.")

# --------------------------------------------------
# 9. Prepare final Markdown document
# --------------------------------------------------

final_content = f"""# Tamil Nadu Paddy Agricultural Schemes

Source: {URL}

Extracted on: {datetime.now().strftime('%d-%m-%Y')}

> Note: This document contains historical scheme
> information published on the TNAU Agritech Portal.
> Current benefits, eligibility and availability
> must be verified with the relevant authorities.

---

## Tamil Nadu State Government Schemes

{tn_content}

---

## Central Government Schemes

{central_content}
"""

# --------------------------------------------------
# 10. Save final Markdown file
# --------------------------------------------------

OUTPUT_FILE.write_text(
    final_content,
    encoding="utf-8"
)

# --------------------------------------------------
# 11. Display execution summary
# --------------------------------------------------

print("\n" + "=" * 55)
print("WEB SCRAPING COMPLETED SUCCESSFULLY")
print("=" * 55)

print(f"Output File       : {OUTPUT_FILE}")
print(f"TN Characters     : {len(tn_content):,}")
print(f"Central Characters: {len(central_content):,}")
print(f"Total Characters  : {len(final_content):,}")
print(f"Total Words       : {len(final_content.split()):,}")
print(f"Total Lines       : {len(final_content.splitlines()):,}")
print(f"File Size         : {OUTPUT_FILE.stat().st_size / 1024:.2f} KB")

print("=" * 55)
