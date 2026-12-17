import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(BASE_DIR, "Blue_Star_IE324YNU_User_Manual.pdf")
DB_PATH = os.path.join(BASE_DIR, "faiss_db")

embeddings = OllamaEmbeddings(model="nomic-embed-text")
llm = ChatOllama(model="llama3.2", temperature=0)

if os.path.exists(DB_PATH) and os.listdir(DB_PATH):
    db = FAISS.load_local(DB_PATH, embeddings, allow_dangerous_deserialization=True)
else:
    loader = PyPDFLoader(PDF_PATH)
    documents = loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_documents(documents)
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(DB_PATH)

retriever = db.as_retriever(search_kwargs={"k": 4})

prompt = ChatPromptTemplate.from_template("""
You are a Blue Star AC customer support chatbot.
You help customers with the Blue Star 2 Ton 3 Star Inverter Split AC.
Model: IE324YNU
Answer the user's question using only the provided context.
Give simple, clear and accurate answers.
If the answer is not available in the context, say that the information is not available in the provided manual.

Context:
{context}

Question:
{question}

Answer:
""")

chain = prompt | llm | StrOutputParser()


def ask_bot(question):
    docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)
    answer = chain.invoke({"context": context, "question": question})

    pages = []
    for doc in docs:
        page = doc.metadata.get("page")
        if page is not None:
            page_number = int(page) + 1
            if page_number not in pages:
                pages.append(page_number)

    return {"answer": answer, "sources": sorted(pages)}
