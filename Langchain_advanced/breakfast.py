import os
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).with_name(".env"))
# Read API key from environment variable
api_key = os.environ["OPENAI_API_KEY"]

# Initialize the model
llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=api_key,
    temperature=0.7
)

# Define the prompt
prompt = """
Suggest exactly 5 healthy breakfast ideas.

Follow these formatting rules:
- Number the ideas from 1 to 5.
- Each idea must occupy exactly one line.
- Do not include any preamble or conclusion.
- Do not include any additional explanations.
"""

# Invoke the model
response = llm.invoke(prompt)

# Print only the response text
print(response.content)