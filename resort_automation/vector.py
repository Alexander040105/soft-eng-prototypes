from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document
import os
import pandas as pd
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
current_dir  = os.getcwd()
df = pd.read_csv(f"{current_dir}\\FAQsSample.csv")
embeddings = OllamaEmbeddings(model="qwen3:1.7b")

db_location = "./chrome_langchain_db"
add_documents = not os.path.exists(db_location)
# Clean column names
df.columns = df.columns.str.strip()

# Verify required columns exist
required_columns = ['Category', 'Question', 'Answer', 'Keywords', 'Context_Type', 'Priority']
missing_columns = [col for col in required_columns if col not in df.columns]
if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# Initialize embeddings model
# Using nomic-embed-text for better FAQ performance (smaller and faster)
embeddings = OllamaEmbeddings(model="nomic-embed-text")
logger.info("Initialized Ollama embeddings with nomic-embed-text model")

# Database location
db_location = os.path.join(current_dir, "chroma_faq_db")

# Check if we need to add documents
add_documents = not os.path.exists(db_location)

if add_documents:
    logger.info("Creating new vector database...")
    documents = []
    ids = []
    
    for i, row in df.iterrows():
        # Combine Question, Answer, and Keywords for rich context
        page_content = f"""
Question: {row.get('Question', '')}
Answer: {row.get('Answer', '')}
Keywords: {row.get('Keywords', '')}
        """.strip()
        
        # Create metadata for filtering and tracking
        metadata = {
            "faq_id": str(i),
            "category": row.get("Category", "General"),
            "question": row.get("Question", ""),
            "context_type": row.get("Context_Type", "informational"),
            "priority": row.get("Priority", "medium"),
            "keywords": row.get("Keywords", "")
        }
        
        # Create document
        document = Document(
            page_content=page_content,
            metadata=metadata,
            id=f"faq_{i}"
        )
        
        documents.append(document)
        ids.append(f"faq_{i}")
    
    logger.info(f"Created {len(documents)} documents for embedding")

# Initialize or load vector store
vector_store = Chroma(
    collection_name="business_faq",
    persist_directory=db_location,
    embedding_function=embeddings,
)

# Add documents if this is first run
if add_documents:
    logger.info("Adding documents to vector store...")
    vector_store.add_documents(documents=documents, ids=ids)
    logger.info("✅ Vector store created successfully!")
else:
    logger.info(f"✅ Loaded existing vector store from {db_location}")

# Create retriever with configurable search parameters
retriever = vector_store.as_retriever(
    search_type="similarity",  # Can also use "mmr" for diversity
    search_kwargs={
        "k": 5,  # Return top 5 most relevant FAQs
        # Optional: Add metadata filters
        # "filter": {"priority": "high"}
    }
)

# Optional: Create category-specific retrievers
def get_category_retriever(category, k=3):
    """Get a retriever filtered by category"""
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": k,
            "filter": {"category": category}
        }
    )

# Optional: Create priority-based retriever
def get_priority_retriever(priority="high", k=5):
    """Get a retriever filtered by priority level"""
    return vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={
            "k": k,
            "filter": {"priority": priority}
        }
    )

# Export main retriever for use in other modules
__all__ = ['retriever', 'vector_store', 'get_category_retriever', 'get_priority_retriever']

# Test the retriever (only when run directly)
if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing FAQ Retriever")
    print("="*60)
    
    test_questions = [
        "What are your business hours?",
        "How much does it cost?",
        "Do you offer support?"
    ]
    
    for question in test_questions:
        print(f"\n📝 Question: {question}")
        results = retriever.invoke(question)
        
        if results:
            print(f"✅ Found {len(results)} relevant FAQs:")
            for idx, doc in enumerate(results[:2], 1):  # Show top 2
                print(f"\n  {idx}. Category: {doc.metadata.get('category')}")
                print(f"     Question: {doc.metadata.get('question')}")
                print(f"     Priority: {doc.metadata.get('priority')}")
        else:
            print("❌ No results found")
    
    print("\n" + "="*60)
    print("✅ Vector store is ready to use!")
    print("="*60)