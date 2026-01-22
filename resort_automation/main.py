from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from vector import retriever
import speech_recognition as sr
import pyttsx3


recognizer = sr.Recognizer()
mic = sr.Microphone()

model = OllamaLLM(model="qwen3:7b")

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

# def speak_ai(text):
#     engine = pyttsx3.init()
#     voices = engine.getProperty('voices')
#     engine.setProperty('voice', voices[1].id)
#     engine.say(text)
#     engine.runAndWait()


retriever.search_kwargs["k"] = 5



while True:
    try:
        question = input("\n🗣️ Ask a question (or 'q' to quit): ")
    except:
        continue

    if question.lower() == "q":
        break

    print(f"\n🗣️ You asked: {question}")

    docs = retriever.invoke(question)
    wiki = "\n\n".join(doc.page_content for doc in docs)

    answer = chain.invoke({"wiki": wiki, "question": question})
    print("\n🤖", answer)
    