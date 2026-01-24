from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from advanced_retriever import advanced_retriever, hybrid_retriever
import speech_recognition as sr
import pyttsx3

recognizer = sr.Recognizer()
mic = sr.Microphone()

model = OllamaLLM(model="qwen3:1.7b")

template = """You are a helpful AI assistant for our business FAQ system.

Instructions:
- Answer based ONLY on the FAQ context provided below
- Be professional, friendly, and concise
- If the exact answer isn't in the context, use the most relevant information available
- If no relevant information exists, politely say you don't have that information

FAQ Context:
{context}

User Question: {question}

Answer:"""

prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model

print("🤖 Advanced FAQ Assistant Ready! (Type 'q' to quit)")
print("=" * 50)
print("\nRetrieval Options:")
print("  - Type your question normally for query expansion")
print("  - Type 'hybrid: <question>' for hybrid search")
print("=" * 50)

while True:
    try:
        user_input = input("\n🗣️ Ask a question (or 'q' to quit): ")
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        break
    except:
        continue

    if user_input.lower() == "q":
        print("👋 Goodbye!")
        break

    # Check for hybrid search mode
    if user_input.lower().startswith("hybrid:"):
        question = user_input[7:].strip()
        retrieval_mode = "Hybrid"
        docs = hybrid_retriever(question)
    else:
        question = user_input
        retrieval_mode = "Query Expansion"
        docs = advanced_retriever(question)

    print(f"\n🗣️ You asked: {question}")
    print(f"🔧 Retrieval mode: {retrieval_mode}")

    # Format context with clear separation
    context_parts = []
    for i, doc in enumerate(docs, 1):
        context_parts.append(f"[Source {i}]\n{doc.page_content}")
    
    context = "\n\n---\n\n".join(context_parts)
    
    # Print retrieved docs for debugging
    print(f"\n📚 Retrieved {len(docs)} relevant FAQs:")
    for i, doc in enumerate(docs, 1):
        print(f"  {i}. Category: {doc.metadata.get('category')}")
        print(f"     Q: {doc.metadata.get('question')[:80]}...")

    answer = chain.invoke({"context": context, "question": question})
    print("\n🤖 Answer:", answer)