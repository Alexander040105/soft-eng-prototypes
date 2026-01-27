from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os
import pandas as pd

current_dir = os.getcwd()
df = pd.read_csv(f"FAQsSample.csv")

# Clean column names
df.columns = df.columns.str.strip()
embeddings = OllamaEmbeddings(model="bge-m3")
# embeddings = OllamaEmbeddings(model="nomic-embed-text")

db_location = "./chroma_langchain_db"
add_documents = not os.path.exists(db_location)

if add_documents:
    documents = []
    ids = []

    for i, row in df.iterrows():
        # IMPROVED: Structure the content more clearly for better embedding
        question = str(row.get("Question", "")).strip()
        answer = str(row.get("Answer", "")).strip()
        category = str(row.get("Category", "")).strip()
        keywords = str(row.get("Keywords", "")).strip()
        
        # Create rich page content with structured format
        page_content = f"""Category: {category}
Question: {question}
Answer: {answer}
Keywords: {keywords}"""

        metadata = {
            "category": category,
            "question": question,
            "answer": answer,
            "keywords": keywords,
            "context_type": str(row.get("Context_Type", "")),
            "priority": str(row.get("Priority", "")),
            "row_id": i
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
    print(f"✅ Added {len(documents)} documents to vector store")

# IMPROVED: Use MMR (Maximum Marginal Relevance) for diverse results
retriever = vector_store.as_retriever(
    search_type="mmr",  # Better than default similarity
    search_kwargs={
        "k": 5,
        "fetch_k": 20,  # Fetch more candidates, return top 5 diverse ones
        "lambda_mult": 0.5  # Balance between relevance and diversity
    }
)