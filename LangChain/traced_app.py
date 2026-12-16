from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
load_dotenv()
prompt = ChatPromptTemplate.from_template(
    "Answer clearly and concisely:\n\n{question}"
)
model = ChatOpenAI(model="gpt-4o-mini")
chain = prompt | model | StrOutputParser()
questions = [
    "Explain LangChain to a beginner in one sentence.",
    "Give three practical uses for semantic search.",
    "Explain LangSmith to a beginner in one sentence",
]
for number, question in enumerate(questions, start=1):
    answer = chain.invoke({"question": question})
    print(f"\n--- Prompt {number} ---")
    print(question)
    print("Answer:")
    print(answer)