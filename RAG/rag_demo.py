import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

print("Tracing:", os.getenv("LANGSMITH_TRACING"))
print("LangSmith key loaded:", bool(os.getenv("LANGSMITH_API_KEY")))
print("OpenAI key loaded:", bool(os.getenv("OPENAI_API_KEY")))
print("Project:", os.getenv("LANGSMITH_PROJECT"))

#Question to answer
question = "What does Customer support bots use to answer questions from a company's help documents?"

#Loading the text file
document_path = Path(__file__).resolve().with_name("llm_document.txt")
loader = TextLoader(str(document_path), encoding="utf-8")
documents = loader.load()

#Split the text file into small chunks
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
chunks = splitter.split_documents(documents)

#Embeddings (Turn text into numbers) using a free local model
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

#Store the chunks in a FAISS vector store
vector_store = FAISS.from_documents(chunks, embeddings)

#Retrieve the 3 most relevant chunks for the question
results = vector_store.similarity_search(question, k=1)
context = "\n\n".join(r.page_content for r in results)

#Answer the question using OpenAI
print("Question: ", question)

if os.environ.get("OPENAI_API_KEY"):
    from openai import OpenAI
    from langsmith.wrappers import wrap_openai #To integrate with Langsmith
   
    #client = OpenAI() 
    base_client = OpenAI()
    client = wrap_openai(base_client)# To integrate with Langsmith
    prompt = "use ONLY this text: \n" + context + "\n\nQuestion:" + question

    response = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"user", "content":prompt}],)

    print("\nANSWER:")
    print(response.choices[0].message.content)
else:
    print("\n(No OPENAI_API_KEY set. Here is the text RAG found:)\n")
    print(context)