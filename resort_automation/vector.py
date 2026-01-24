from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os
import pandas as pd

current_dir  = os.getcwd()
df = pd.read_csv(f"{current_dir}\\FAQsSample.csv")

# CSV_PATH = os.path.join(
#     PROJECT_ROOT,
#     "scraped_pages",
#     "terraria_dataChunks.csv"
# )

# df = pd.read_csv(CSV_PATH)

# Clean column names (important)
df.columns = df.columns.str.strip()
embeddings = OllamaEmbeddings(model="nomic-embed-text")

# db_location = os.path.join(PROJECT_ROOT, "chroma_langchain_db")
db_location = "./chrome_langchain_db"
add_documents = not os.path.exists(db_location)

if add_documents:
    documents = []
    ids = []

    for i, row in df.iterrows():
        page_content = " ".join(
            str(x) for x in [
                row.get("Category", ""),
                row.get("Question", ""),
                row.get("Answer", "")
            ]
            if pd.notna(x)
        )

        metadata = {
            "category": str(row.get("Category", i)),
            "question": row.get("Question"),
            "answer": row.get("Answer"),
            "keywords": row.get("Keywords"),
            "context_type": row.get("Context_Type"),
            "priority": row.get("Priority"),
        }

        document = Document(
            page_content=page_content,
            metadata=metadata,
            id=str(i)
        )

        documents.append(document)
        ids.append(str(i))

vector_store = Chroma(
    collection_name="sample_faqs",
    persist_directory=db_location,
    embedding_function=embeddings,
)

if add_documents:
    vector_store.add_documents(documents=documents, ids=ids)


retriever = vector_store.as_retriever(
    search_kwargs={"k": 5}
)