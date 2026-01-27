from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from .vector import retriever
# import speech_recognition as sr
# import pyttsx3

# recognizer = sr.Recognizer()
# mic = sr.Microphone()

model = OllamaLLM(model="qwen3:1.7b")

# IMPROVED TEMPLATE with better instructions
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

print("🤖 FAQ Assistant Ready! (Type 'q' to quit)")
print("=" * 50)
def ask_ai(question: str):
    while True:
        # try:
        #     question = input("\n🗣️ Ask a question (or 'q' to quit): ")
        # except KeyboardInterrupt:
        #     print("\n👋 Goodbye!")
        #     break
        # except:
        #     continue

        # if question.lower() == "q":
        #     print("👋 Goodbye!")
        #     break

        print(f"\n🗣️ You asked: {question}")

        # Retrieve documents
        docs = retriever.invoke(question)
        
        # IMPROVED: Format context with clear separation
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
        return answer