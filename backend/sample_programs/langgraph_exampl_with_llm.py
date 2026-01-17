from langchain_google_genai import ChatGoogleGenerativeAI 
from langgraph.graph import StateGraph , END 
import os 
from typing import TypedDict, Literal , List
from dotenv import load_dotenv
from pydantic import BaseModel, Field

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash", 
    temperature = 0 , 
    api_key = api_key
)

class IntentSchema(BaseModel):
    intent : Literal["order", "query"]

class OrderIntent(BaseModel):
    order : str
class Response(BaseModel):
    response : str

class State(TypedDict):
    message : str 
    intent : str 
    orders : List[str]
    response : str

def start_node(state: State):

    user_message = state['message']
    prompt = "check if the user wants to place and order , ask a query"
    structured_llm = llm.with_structured_output(IntentSchema)
    resposne = structured_llm.invoke(prompt)
    state['intent'] = resposne.intent

    return state 


def decesion_node( state : State):
    return state['intent']

def order_node(state : State ):
    user_message = state['message']
    structured_llm = llm.with_structured_output(OrderIntent)
    response = llm.invoke(f'extract order from message : {user_message}')
    order = response.order
    state['orders'].append(order)
    print("bot : thanks for order")
    return state

def query_node(state : State):
    user_message = state['message']
    structured_llm = llm.with_structured_output(Response)
    response = structured_llm.invoke(f"you are a restraunt assitant respond to user query: {user_message}")
    print("bot: ", response.response)


    
    


graph = StateGraph(State)


graph.add_node("start_node", start_node)
graph.add_node("order_node", order_node)
graph.add_node("query_node", query_node)

graph.set_entry_point("start_node")

graph.add_conditional_edges(

    "start_node", 
    decesion_node ,
    {
        "order": "order_node",
        "query": "query_node"
    }

)

graph.add_edge('order_node', END)
graph.add_edge('query_node', END)

app = graph.compile()

state = {

    "message" : 'i want a chicken biriyani' ,
    "orders": [], 
    "response": "",
    "intent": ""
}

state = app.invoke(state)

print(state)