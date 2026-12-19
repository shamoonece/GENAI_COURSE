from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from dotenv import load_dotenv

load_dotenv()


llm = ChatOpenAI(model="gpt-4o-mini" )
response = llm.invoke("Explain Python in a single sentence")
# print(response.content)
# for chunk in llm.stream("Explain Python in a single sentence"):
#     print(chunk.content, end="", flush=True)
messages = [
    SystemMessage(content="You are a personal assistant"),
    HumanMessage(content="My name is Shamoon and wife name is Sheerin and my daughter name is Musfira and son name is Faisal")
]
response = llm.invoke(messages)
print(response.content)
messages.append(response)
messages.append(HumanMessage(content="List all members in my family"))

response = llm.invoke(messages)
print(response.content)


