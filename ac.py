import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser


# ----------------------------------
# STEP 1: CONFIGURATION
# ----------------------------------

PDF_PATH = "/home/student/ac manual/Blue_Star_IE324YNU_User_Manual.pdf"
DB_PATH = "faiss_db"


# ----------------------------------
# STEP 2: INITIALIZE MODELS
# ----------------------------------

embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


# ----------------------------------
# STEP 3: CREATE / LOAD FAISS DB
# ----------------------------------

if os.path.exists(DB_PATH) and os.listdir(DB_PATH):

    print("Loading FAISS database...")

    db = FAISS.load_local(
        DB_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

else:

    print("Creating FAISS database...")

    loader = PyPDFLoader(PDF_PATH)
    documents = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    db = FAISS.from_documents(
        chunks,
        embeddings
    )

    db.save_local(DB_PATH)

    print("FAISS database created!")


# ----------------------------------
# STEP 4: RETRIEVER
# ----------------------------------

retriever = db.as_retriever(
    search_kwargs={"k": 4}
)


# ----------------------------------
# STEP 5: CHATBOT PROMPT
# ----------------------------------

prompt = ChatPromptTemplate.from_template("""
You are a Blue Star AC customer support chatbot.

You help customers with the Blue Star
2 Ton 3 Star Inverter Split AC.

Model: IE324YNU

Answer the user's question using only the
provided context.

Give simple, clear and accurate answers.

If the answer is not available in the context,
say that the information is not available
in the provided manual.

Context:
{context}

Question:
{question}

Answer:
""")


# ----------------------------------
# STEP 6: CHATBOT FUNCTION
# ----------------------------------

def ask_bot(question):

    docs = retriever.invoke(question)

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    response = (
        prompt
        | llm
        | StrOutputParser()
    ).invoke({
        "context": context,
        "question": question
    })

    return response


# ----------------------------------
# STEP 7: CHATBOT INTERFACE
# ----------------------------------

def main():
    print("\n================================")
    print("     BLUE STAR AC CHATBOT")
    print("================================")
    print("Ask anything about your AC!")
    print("Type exit to stop.\n")

    while True:
        question = input("You: ").strip()

        if question.lower() in {"exit", "quit"}:
            print("Bot: Thank you for using Blue Star AC Chatbot!")
            break

        if not question:
            continue

        try:
            result = ask_bot(question)
            print("\nBot:", result["answer"])
            if result["sources"]:
                print("Sources: pages", ", ".join(map(str, result["sources"])))
            print()
        except Exception as exc:
            print("Error:", exc)


if __name__ == "__main__":
    main()
