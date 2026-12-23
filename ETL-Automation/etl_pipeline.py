import json
import os
from dotenv import load_dotenv
from openai import OpenAI
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from .env file
load_dotenv()

# Initialize the OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# File paths
# INPUT_FILE = "student_enrollment_raw.csv"
# OUTPUT_FILE = "cleaned_students.csv"
INPUT_FILE = BASE_DIR / "student_enrollment_raw.csv"
OUTPUT_FILE = BASE_DIR / "cleaned_students.csv"


# ---------------------------------------------------------
# STEP 1 & 2: EXTRACT (Load and Read the CSV file)
# ---------------------------------------------------------
def extract_data(file_path):
  print(f"Loading data from {file_path}...")
  # Read CSV into a pandas DataFrame (convert all to string so pandas doesn't drop/mangle bad data)
  df = pd.read_csv(file_path, dtype=str).fillna("")
  print(f"Successfully loaded {len(df)} rows.")
  return df


# ---------------------------------------------------------
# STEP 3: TRANSFORM (Clean the data using OpenAI)
# ---------------------------------------------------------
def transform_with_openai(df):
  print("Sending data to OpenAI for cleaning...")

  # Convert the DataFrame to a CSV string to send in the prompt
  raw_csv_text = df.to_csv(index=False)

  prompt = f"""
    Act as an expert ETL data cleaning specialist.

Clean and standardize the following student record.

Data cleaning rules:
Student_ID: Remove unnecessary spaces and convert to uppercase.
Name: Remove extra spaces and convert to title case.
Email: Convert to lowercase and validate the email format. Set invalid email addresses to null.
Phone: Remove spaces, hyphens and unnecessary special characters. Return as a string. Set invalid phone numbers to null.
Course: Standardize the course name capitalization.
Email_Valid: Evaluate id the email looks logically valid (True/False)
Fee_Paid: Convert yes, y, true and 1 to true. Convert no, n, false and 0 to false.
Convert missing or empty values to null.
Do not invent missing information.
Preserve all original fields.
Return only a valid JSON object without explanations or Markdown formatting.

    Raw CSV Data:
    {raw_csv_text}
    """

  response = client.chat.completions.create(
      model="gpt-4o-mini",  # Fast, cheap, and accurate for data cleaning
      messages=[
          {
              "role": "system",
              "content": (
                  "You are a precise data cleaning assistant that only outputs"
                  " valid JSON."
              ),
          },
          {"role": "user", "content": prompt},
      ],
      response_format={"type": "json_object"},  # Guarantees valid JSON output
      temperature=0,  # Keeps the output deterministic and consistent
  )

  # Parse the JSON response back into a Python dictionary
  cleaned_json = json.loads(response.choices[0].message.content)
  cleaned_df = pd.DataFrame(cleaned_json["students"])

  print(f"Data cleaned! Returning {len(cleaned_df)} rows.")
  return cleaned_df


# ---------------------------------------------------------
# STEP 4: LOAD (Create the final cleaned CSV file)
# ---------------------------------------------------------
def load_data(df, output_path):
  print(f"Saving cleaned data to {output_path}...")
  df.to_csv(output_path, index=False)
  print("ETL pipeline completed successfully!")


# ---------------------------------------------------------
# ORCHESTRATION: Run the full pipeline
# ---------------------------------------------------------
if __name__ == "__main__":
  raw_df = extract_data(INPUT_FILE)
  cleaned_df = transform_with_openai(raw_df)
  load_data(cleaned_df, OUTPUT_FILE)