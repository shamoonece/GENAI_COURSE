import os
from dotenv import load_dotenv
load_dotenv()
from crewai import Agent, Task, Crew, LLM
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

facts="""My Company is called App Store
Founded on 2026
We built simple apps, aiming to simplify current day to day life trends
We sell these apps with very less charges"""

knowledge = StringKnowledgeSource(content=facts)

agent = Agent(
    role="Company Helper",
    goal="Answer using only company knowledge",
    backstory="You know all about App Store",
    llm=llm
)

task = Task(
    description="What year company is founded ?",
    expected_output="short answer from the company facts",
    agent=agent
)

crew = Crew(
    agents=[agent],
    tasks=[task],
    knowledge_sources=[knowledge]
)

result = crew.kickoff()
print(result)