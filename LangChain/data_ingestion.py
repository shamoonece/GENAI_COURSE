from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import numpy as np

embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
print("Embedding model is ready!")

#Small knowledge base
text = ["Python is a programming language",
"Streamlit is used to build web apps",
"Dogs are friendly animals",
"cats like to sleep a lot"
]

vector_store = FAISS.from_texts(text, embeddings)
print("All text are stored in the vector store!")

# query = "who likes to sleep?  Dogs or Cats"
# results = vector_store.similarity_search(query, k=2)

# print("Top matches for : ", query)
# for r in results:
#     print("-",r.page_content)

vector_store.save_local("my_store")
vector_store = FAISS.load_local("my_store", embeddings, allow_dangerous_deserialization=True)

retriever = vector_store.as_retriever(search_kwargs={"k":1})
question = "Who sleeps a lot"

result = retriever.invoke(question)
for r in result:
    print(r.page_content)

# vector = embeddings.embed_query(text)
# print("How many numbers in this vector ? ", len(vector))
# print("First 5 numbers:", vector[:5])

# def similarity(a,b):
#     a, b = np.array(a), np.array(b)
#     return np.dot(a,b) / (np.linalg.norm(a) * np.linalg.norm(b))

# v1 = embeddings.embed_query("Car")
# v2 = embeddings.embed_query("Bus")
# v3 = embeddings.embed_query("House")

# print("similar", round(similarity(v1, v2),2))
# print("different", round(similarity(v1, v3),2))


# loader = TextLoader("D:\\Personal\\Islamic\\History.txt", encoding="utf-8")
# documents = loader.load()
# print("Number of documents: ", len(documents))
# print("Content")
# print(documents[0].page_content)

# pdfLoader = PyPDFLoader("D:\\Professional\\SocialEagle\\50_Powerful_Prompt_Keywords.pdf")
# pdfDocuments = pdfLoader.load()
# print("Number of documents: ", len(pdfDocuments))
# print("Content")
# print(pdfDocuments[2].page_content)

# long_text="""Role + Task + Context + Few-shot + Response
# RTCFR is a simple prompt framework that helps you get clear, structured, and useful answers from AI tools like
# ChatGPT, Claude, Gemini, and AI agents.
# RTCFR is not only for user prompts. It is also useful for system prompts, developer instructions, AI agent
# prompts, and tool-use prompts.

# RTCFR is not just a prompt writing method. It is a prompt engineering structure for
# system prompts, user prompts, and AI agent tool-use prompts.
# A system prompt is the base instruction that controls how the AI should behave before the user asks anything. It is not
# a one-time request. RTCFR helps you define the assistant clearly.
# R - Role: You are a senior AI automation assistant.
# T - Task: Help users build n8n workflows step by step.
# C - Context: Users are beginners from a Tamil audience learning practical automation.
# F - Few-shot: Use examples like Google Sheets to Gmail, form to ticket system, and lead capture automation.
# R - Response: Always give workflow steps, required nodes, sample prompt, and error handling.
# """


# splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
# chunks = splitter.split_text(pdfDocuments)
# chunks = splitter.split_documents(pdfDocuments)
# print("Number of Chunks: ", len(chunks))
# for i, chunk in enumerate(chunks):
#     print(f"\nChunk {i+1}:")
#     print(chunk) 