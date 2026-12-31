import os
from dotenv import load_dotenv
load_dotenv()
from crewai_tools import FileReadTool
from crewai import LLM, Agent, Task, Crew

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

text = """Our shop is open from 10 AM to 5 PM
We sell Shoes, Bags, Belts
Items can be returned within 7 days"""

with open("shop_info.txt","w") as f:
    f.write(text)

file_Tool = FileReadTool(file_path="shop_info.txt")

assistant = Agent(
    role="Shop Assistant",
    goal="Answer question using the shop file",
    backstory="Read the shop file and answer",
    tools=[file_Tool],
    llm=llm
)

task = Task(
    description="Using the file Can we return items after 10 days",
    expected_output="items return duration",
    agent=assistant
)

crew = Crew(agents=[assistant], tasks=[task])

result = crew.kickoff()

print(result)