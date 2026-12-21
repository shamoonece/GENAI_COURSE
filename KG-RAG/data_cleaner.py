
import sys
import json
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

INPUT_FILE = Path("data/schemes.json")
OUTPUT_FILE = Path("data/cleaned_schemes.json")


# Map website field labels to JSON properties
FIELD_MAPPING = {
    "Concerned Department:": "department",
    "Concerned District:": "district",
    "Organisation Name:": "organisation",
    "Scheme Details:": None,
    "Scheme Title/Name:": "title",
    "Associated Scheme:": "associated_scheme",
    "Sponsered By:": "sponsored_by",
    "Funding Pattern:": "funding_pattern",
    "Beneficiaries:": "beneficiary",
    "Types of Benefits:": "benefit_type",
    "Eligibility criteria:": "eligibility",
    "Income:": "income",
    "Age From:": "age_from",
    "Age To:": "age_to",
    "Community:": "community",
    "How To avail:": "application_process",
    "Validity of the Scheme:": "validity",
    "Introduced On:": "introduced_on",
    "Description:": "description",
    "Scheme Type:": "scheme_type",
    "Uploaded File:": "uploaded_file"
}


def clean_scheme(scheme):

    result = {
        "scheme_name": scheme["scheme_name"],
        "source_url": scheme["source_url"],
        "scraped_at": scheme.get("scraped_at")
    }

    current_field = None

    lines = scheme["content"].splitlines()

    for line in lines:

        line = line.strip()

        if line in FIELD_MAPPING:

            current_field = FIELD_MAPPING[line]

            if current_field:
                result[current_field] = []

        elif current_field and line:

            result[current_field].append(line)

    # Convert lists into readable strings
    for field in FIELD_MAPPING.values():

        if field:

            value = " ".join(
                result.get(field, [])
            ).strip()

            # Handle empty or unavailable values
            if value.lower() in ["", "-", "na"]:

                result[field] = None

            else:

                result[field] = value

    return result


def main():

    with open(
        INPUT_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        schemes = json.load(file)

    print(f"Total input schemes: {len(schemes)}")

    cleaned_schemes = []

    for index, scheme in enumerate(schemes, 1):

        cleaned = clean_scheme(scheme)

        cleaned_schemes.append(cleaned)

        print(
            f"[{index}/{len(schemes)}] "
            f"Cleaned: {scheme['scheme_name']}"
        )

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            cleaned_schemes,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nData cleaning completed.")

    print(
        f"Total cleaned schemes: "
        f"{len(cleaned_schemes)}"
    )

    print(f"Output file: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
