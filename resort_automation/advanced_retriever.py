from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
import os

# Initialize
# embeddings = OllamaEmbeddings(model="nomic-embed-text")
embeddings = OllamaEmbeddings(model="mxbai-embed-large")
# embeddings = OllamaEmbeddings(model="bge-mb3")
model = OllamaLLM(model="qwen3:1.7b")

db_location = "./chroma_langchain_db"
vector_store = Chroma(
    collection_name="sample_faqs",
    persist_directory=db_location,
    embedding_function=embeddings,
)

base_retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 5, "fetch_k": 20, "lambda_mult": 0.5}
)

# Query Expansion for better retrieval
query_expansion_template = """Rephrase this question in 2 different ways to help search an FAQ database:

Question: {question}

Rephrasings (one per line):"""

query_expander = PromptTemplate.from_template(query_expansion_template) | model


def advanced_retriever(question: str, k: int = 5):
    """
    Advanced retriever with query expansion
    """
    # Expand the query
    expanded = query_expander.invoke({"question": question})
    search_queries = [question] + [q.strip() for q in expanded.strip().split('\n') if q.strip()][:2]
    
    print(f"\n🔍 Searching with {len(search_queries)} query variations:")
    for i, q in enumerate(search_queries, 1):
        print(f"   {i}. {q}")
    
    # Retrieve from all queries
    all_docs = []
    for q in search_queries:
        try:
            all_docs.extend(base_retriever.invoke(q))
        except:
            continue
    
    # Remove duplicates by row_id
    seen_ids = set()
    unique_docs = []
    for doc in all_docs:
        row_id = doc.metadata.get("row_id")
        if row_id not in seen_ids:
            unique_docs.append(doc)
            seen_ids.add(row_id)
    
    return unique_docs[:k]


def hybrid_retriever(question: str, k: int = 5):
    """
    Hybrid retriever combining semantic and keyword search
    """
    # Get semantic results
    semantic_docs = base_retriever.invoke(question)
    
    # Simple keyword matching
    question_lower = question.lower()
    question_words = set(question_lower.split())
    keyword_docs = []
    
    # Search more documents for keyword matching
    all_docs = vector_store.similarity_search("", k=100)
    
    for doc in all_docs:
        keywords = doc.metadata.get("keywords", "").lower()
        question_text = doc.metadata.get("question", "").lower()
        
        # Check if any query words match keywords or question
        keyword_words = set(keywords.split())
        question_doc_words = set(question_text.split())
        
        if question_words & keyword_words or question_words & question_doc_words:
            keyword_docs.append(doc)
    
    # Combine and deduplicate
    all_docs = semantic_docs + keyword_docs
    seen = set()
    unique = []
    for doc in all_docs:
        doc_id = doc.metadata.get("row_id")
        if doc_id not in seen:
            unique.append(doc)
            seen.add(doc_id)
    
    return unique[:k]