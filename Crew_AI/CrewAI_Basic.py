from dotenv import load_dotenv
load_dotenv()
from crewai import LLM, Agent, Task, Crew
import asyncio

llm = LLM(model="gpt-4o-mini")
print("OpenAI brain is ready!")

helper = Agent(
    role="Helper",
    goal="Answer questions simply",
    backstory="you explain things to beginner",
    llm=llm
)
print("Agent created with the OpenAI Brain", helper.role)

simpler = Task(description="What is the core Business of NVIDIA", expected_output="A simple 2 line detail",agent=helper)
print("Task Ready")

crew = Crew(agents=[helper], tasks=[simpler])

result = crew.kickoff()
print(result)