import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, LLM
from CrewAI_Tools import FileReadTool

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

read_tool = FileReadTool()

reader = Agent(
    role="File Reader",
    goal="Read files and answer about them",
    backstory="You carefully read files",
    tools=[read_tool],
    llm=llm
)

