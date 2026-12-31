import os
from dotenv import load_dotenv
load_dotenv()
from crewai import Agent, Process, Task, Crew, LLM

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

researcher = Agent(
    role="Researcher",
    goal="Find Facts",
    backstory="You find facts",
    llm=llm
)

writer = Agent(
    role="Writer",
    goal="Write Text",
    backstory="You write text",
    llm=llm
)

job = Task(
    description="Research and write 3 lines about the ocean",
    expected_output="3 short lines"
)


crew = Crew(
    agents=[researcher, writer],
    tasks=[job],
    process=Process.Hierarchial,
    manager_llm=llm
)

result = crew.kickoff()

print(result)