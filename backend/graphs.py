
### import the modules 

from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
from langgraph.graph import StateGraph , END 
from typing import TypedDict , List
from pydantic import BaseModel , Field
import sys


### load api key from dot env

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")


### initialize LLM

llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash",
    temperature = 0 ,
    api_key = api_key

)

### Create State

class State(TypedDict):
    subject : str 
    current_topic : str
    weak_topic : str
    days : int
    steps : List[str]
    action : str 
    important_topics : List[str]

### Create Output Schemas

class Question(BaseModel):
    question : str 
    answer : str

class RoadMap(BaseModel):
    steps : List[str]
    important_topics : List[str]

class Lesson(BaseModel):
    lesson_text : str 
    sample_questions : List[Question]

class Quiz ( BaseModel):
    questions : List[Question]

class Explanation(BaseModel):
    correct : bool 
    explanation : str


### Create Nodes

def entry_node(state:State):
    return state

def router(state:State):
    return state['action']


def generate_roadmap(state:State):
    structured_llm = llm.with_structured_output(RoadMap)
    prompt = f"you are a Study Planner ai based on this student profile { { 'subject' : {state['subject']}, 'weak_topic': {state['weak_topic']} , 'days': {state['days']} }} create simple daywise study plan with important topics"
    result = structured_llm.invoke(prompt)
    state['steps'] = result.steps
    state['important_topics'] =  result.important_topics
    return state

def teach( state: State):
    structured_llm = llm.with_structured_output(Lesson)
    prompt = f"you are a friendly ai teacher, explain this topic {state['current_topic']} in simple terms for a beggineer, the content should be simple and efficeint for exams. also return some sample questions"
    output = structured_llm.invoke(prompt)
    print(output.lesson_text)
    for question in output.sample_questions:
        print(question.question)
        print(question.answer)
    return state

def quiz (state : State):
    structured_llm = llm.with_structured_output(Quiz)
    stuctured_llm2 = llm.with_structured_output(Explanation)

    prompt = f"create 3 sample practice questions on the topic {state['current_topic']}"
    output = structured_llm.invoke(prompt)
    questions = output.questions
    for question in questions:
        print(question.question)
        answer = input("answer: ")
        result = stuctured_llm2.invoke(f'evaluate {answer} for question {question.question} and give a feedback or explanation')
        if result.correct:
            print("your answer is correct")
        else:
            print("your anwer is incorrect")
        print(result.explanation)

### Initlizeing Graph
        
graph = StateGraph(State)


### Add Nodes to Graph

graph.add_node("entry_node",entry_node)
graph.add_node("generate_roadmap", generate_roadmap)
graph.add_node("teach", teach )
graph.add_node("quiz", quiz)


### Create Edges 

graph.add_conditional_edges(
    "entry_node",
    router ,
    {
        "roadmap" : "generate_roadmap",
        "teach" : "teach"
    }
)


### Adding Edges

graph.add_edge("teach", "quiz")
graph.add_edge("quiz", END)
graph.add_edge("generate_roadmap", END)

graph.set_entry_point("entry_node")


### Compiling the Graph

app = graph.compile()


### initilizing the state

state = {
    'subject' : [],
    'weak_topic':'',
    'days': '',
    'current_topic': '',
    'action': '',
    "important_topics": [],
    'steps': []

}

### Main Loop

if __name__ == "__main__":
    while True:
        if state['steps'] == []:
            state['subject'] = input("subject: ")
            state['days'] =  input('days: ')
            state['weak_topic'] = input('weak_topic')
    
            state['action'] = 'roadmap'
            state =app.invoke(state)
    
            for step in state['steps']:
                print(step)
            for topic in state['important_topics']:
                print(topic)
        
        state['current_topic'] = input("what do you want to learn now: ")
        state['action'] = 'teach'
        state = app.invoke(state)
    
