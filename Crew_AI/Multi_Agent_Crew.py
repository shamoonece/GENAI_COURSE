import os
from dotenv import load_dotenv
load_dotenv()
from crewai import Agent, Task, Crew, LLM

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)
reporter = Agent(
    role="Reporter",
    goal="Find key facts about a topic",
    backstory="You gather clear, true facts",
    llm=llm
)

editor = Agent(
    role="Editor",
    goal="Turn facts into a short, neat article",
    backstory="You write polished, simple articles",
    llm=llm
)

find_facts = Task(
    description="Find 3 key facts about self driven cars",
    expected_output="3 short facts",
    agent=reporter
)

write_article = Task(
    description="Use the facts to write a 4 sentence article",
    expected_output="A Short 4 sentence article",
    agent=editor
)

articleCrew = Crew(
    agents=[reporter, editor],
    tasks=[find_facts, write_article]
)

final_article = articleCrew.kickoff()

print(final_article)