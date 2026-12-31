import os
from dotenv import load_dotenv
load_dotenv()
from crewai_tools import SerperDevTool
from crewai import LLM, Agent, Task, Crew, Process

api_key = os.getenv("OPENAI_API_KEY")
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

search_tool = SerperDevTool()

Researcher = Agent(
    role="Technology News Researcher",
    goal="Find the three most significant technology news stories published today.",
    backstory="You are an experienced technology journalist, who verifies news using reliable online sources",
    tools=[search_tool],
    verbose=True,
    llm=llm
)

Writer = Agent(
    role="Technology Newsletter Writer",
    goal="Convert verified research into a clear and concise five-line newsletter",
    backstory="You are a skilled newsletter editor who writes accessible summaries using only the research supplied to you",
    llm=llm,
    allow_delegation=False,
    verbose=True
)


ResearcherTask = Task(
    description="""Search the web on Top 3 tech news stories of today
    For each story, provide a headline, a short factual summary, publication date and source URL""",
    expected_output="""Three distinct verified technology news stories with headlines, summaries, publication dates
        and source URLs""",
    agent=Researcher
)

WriterTask = Task(
    description="""Using only the supplied research, write a
    technology newsletter for {today}
    Line 1: Newsletter title and date.
    Lines 2-4: One story per line, with a concise summary and source URL.
    Line 5: A brief closing takeaway.
    If a story is unavailable, state that in its line.
    Do not search or invent facts.
    """,
    expected_output="""Exactly 5 non-empty lines: one title, three news story lines with Bulletin numbered points and one closing takeaway with heading: Why it matters: """,
    context=[ResearcherTask],
    agent=Writer,
    guardrail_max_retries=2
)

crew = Crew(
    agents=[Researcher, Writer],
    tasks=[ResearcherTask, WriterTask],
    process=Process.sequential,
    verbose=True
    )

result = crew.kickoff()
print(result)