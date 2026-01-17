from langchain_community.chat_models import ChatOllama
from langchain.schema import HumanMessage

chat = ChatOllama(model="mistral")

response = chat.invoke([
    HumanMessage(content="Create a 3-day study plan for Python")
])

print(response.content)
