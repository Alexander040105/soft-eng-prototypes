from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector import retriever
import speech_recognition as sr
import pyttsx3


recognizer = sr.Recognizer()
mic = sr.Microphone()

model = OllamaLLM(model="qwen3:1.7b")

template = """
You are a helpful AI assistant for our business.
Answer questions professionally and accurately based on the provided FAQ context.
If the information is not in the FAQ context, politely inform the user that you don't have that information and suggest they contact support.

FAQ Context:
{context}

User Question:
{question}

Provide a clear, concise, and friendly response:
"""

prompt = ChatPromptTemplate.from_template(template)
chain = prompt | model




while True:
    try:
        question = input("\n🗣️ Ask a question (or 'q' to quit): ")
    except:
        continue

    if question.lower() == "q":
        break

    print(f"\n🗣️ You asked: {question}")

    docs = retriever.invoke(question)
    context = "\n\n".join(doc.page_content for doc in docs)

    answer = chain.invoke({"context": context, "question": question})
    print("\n🤖", answer)
    