import os
from dotenv import load_dotenv
load_dotenv()
from crewai.tools import tool
from crewai import LLM, Agent, Task, Crew

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

@tool("Add Tool")
def Add_Numbers(a: int, b: int) -> int:
    """Add two numbers together and return the result"""
    return a + b

math_agent = Agent(
    role="Maths Teacher",
    goal="Teach math subjects",
    backstory="You teach Maths to students till Grade 8",
    tools=[Add_Numbers],
    llm=llm
)


math_task = Task(
    description="What is 3456 + 2345",
    expected_output="The number answer",
    agent=math_agent
)

crew = Crew(agents=[math_agent],tasks=[math_task])

math_result = crew.kickoff()

print(math_result)