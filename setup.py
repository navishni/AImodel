import sys
print("Python executing this script:", sys.executable)
import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
DATA_PATH = "allbooks/"
CHROMA_PATH = "chroma_db"
EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "mistral"
CONTEXT_WINDOW = 8192
load_dotenv()
def load_documents():
    all_documents = []
    for filename in os.listdir(DATA_PATH):
        if filename.endswith(".pdf"):
            pdf_path = os.path.join(DATA_PATH, filename)
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            print(f"✅ Loaded {len(documents)} page(s) from: {filename}")
            all_documents.extend(documents)
    print(f"\n📚 Total pages loaded: {len(all_documents)}")
    return all_documents

# === Step 2: Chunk Text ===
def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False
    )
    chunks = splitter.split_documents(documents)
    print(f"✂️ Split into {len(chunks)} chunks")
    return chunks

# === Step 3: Embeddings ===
def get_embedding_function(model_name=EMBED_MODEL):
    embeddings = OllamaEmbeddings(model=model_name)
    print(f"🧠 Embedding model initialized: {model_name}")
    return embeddings

# === Step 4: Index to Vector Store ===
def index_documents(chunks, embedding_function, persist_directory=CHROMA_PATH):
    print(f"🔎 Indexing {len(chunks)} chunks...")
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_function,
        persist_directory=persist_directory
    )
    vectorstore.persist()
    print(f"✅ Index complete. Data saved to: {persist_directory}")
    return vectorstore

# === Step 5: Load Existing Vector Store ===
def get_vector_store(embedding_function, persist_directory=CHROMA_PATH):
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_function
    )
    print(f"📂 Loaded vector store from: {persist_directory}")
    return vectorstore

# === Step 6: Create RAG Chain ===
def create_rag_chain(vector_store, llm_model_name=LLM_MODEL, context_window=CONTEXT_WINDOW):
    llm = ChatOllama(model=llm_model_name, temperature=0, num_ctx=context_window)
    print(f"🤖 LLM initialized: {llm_model_name} (ctx: {context_window})")

    retriever = vector_store.as_retriever(search_type="similarity", search_kwargs={"k": 3})
    print("🔍 Retriever ready.")

    prompt_template = """Answer the question based ONLY on the following context:
{context}

Question: {question}
"""
    prompt = ChatPromptTemplate.from_template(prompt_template)
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    print("🧬 RAG chain ready.")
    return rag_chain

# === Main Program ===
if __name__ == "__main__":
    embedding_function = get_embedding_function()

    if not os.path.exists(CHROMA_PATH):
        docs = load_documents()
        chunks = split_documents(docs)
        vector_store = index_documents(chunks, embedding_function)
    else:
        vector_store = get_vector_store(embedding_function)

    rag_chain = create_rag_chain(vector_store)

    # Interactive Q&A
    while True:
        query = input("\n❓ Ask a question (or type 'exit'): ")
        if query.strip().lower() in ["exit", "quit"]:
            print("👋 Exiting.")
            break
        answer = rag_chain.invoke(query)
        print("\n🤖 Answer:\n", answer)
