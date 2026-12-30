import os
from dotenv import load_dotenv
load_dotenv()
from crewai import Agent, Task, Crew, LLM

# Step 1: Get the city name from the user
city = input("Enter the city you want to visit: ").strip()

if not city:
    raise ValueError("Please enter a valid city name.")

# Step 2: Read the API key from the environment variable
api_key = os.getenv("OPENAI_API_KEY")

if not api_key:
    raise ValueError("OPENAI_API_KEY is not configured.")

# Step 3: Configure the LLM
llm = LLM(
    model="openai/gpt-4o-mini",
    api_key=api_key
)

# Step 4: Create the Travel Planner Agent
travel_agent = Agent(
    role="You are an experienced travel planner.",
    goal=(
        "Your goal is to recommend the three best tourist "
        "attractions in the city selected by the user."
    ),
    backstory=(
        "You are a knowledgeable travel consultant with years "
        "of experience helping tourists discover popular landmarks, "
        "historical attractions and cultural destinations."
    ),
    llm=llm,
    verbose=True
)

# Step 5: Create the Task
travel_task = Task(
    description=(
        f"Recommend exactly 3 places to visit in {city}. "
        "Provide the name of each place and a short explanation "
        "of why tourists should visit it."
    ),
    expected_output=(
        "A numbered list of exactly 3 tourist attractions. "
        "Each item must contain the place name followed by "
        "a brief description of one or two sentences."
    ),
    agent=travel_agent
)

# Step 6: Assemble the Crew
travel_crew = Crew(
    agents=[travel_agent],
    tasks=[travel_task],
    verbose=True
)

# Step 7: Execute the Crew
result = travel_crew.kickoff()

# Step 8: Print the final result
print("\n===== TRAVEL RECOMMENDATIONS =====\n")
print(result.raw)
